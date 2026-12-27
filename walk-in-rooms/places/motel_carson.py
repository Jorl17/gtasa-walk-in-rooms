"""U Get Inn Motel in Fort Carson: three ground-floor units of des_stwnmotel03 (desert roadside motel, 1992).

Two guest rooms (101 and 102) opening off the west parking courtyard and a tiny street-facing office on the south end:
rough sand-coloured stucco walls with faded teal trim, brown shag carpet, cactus-print bedspreads, a painted desert coyote
over each bed, humming wall air conditioners under the front windows, buzzing CRT televisions on steel wall brackets
with security chains, ice buckets with tongs and cups, washbasin vanities with mirrors and towels, worn luggage racks with
duffel bags and suitcases, and a tiny office with check-in desk, key rack (101 & 102 checked out), vintage till, brass
desk bell, guest register, coffee carafe, Fort Carson map, glowing VACANCY window sign, and spare ice station.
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

p = Place('MotelCarson', 'des_stwnmotel03', (-66, 1223), 102660, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of des_stwnmotel03 (rotated 90 deg CCW from world: local +x = world -y South, local +y = world +x East):
#   Ground floor enclosed shell: x = -12.734 to +10.000 (4 bays of 5.68 m), y = -2.992 (courtyard) to +2.211 (back)
#   Ground pavement s_bit_03 sits at z = 0.008; upper floor slab begins at z = 2.508.
F, H = 0.06, 2.48                   # 5.2 cm above s_bit_03 (0.008); cozy 2.42 m ceiling right below 2.508 slab
Y_OUT_F, Y_OUT_B = -2.992, 2.211    # outer faces of courtyard front wall and east back wall
X_OUT_E = 10.000                    # outer face of south street-end wall
YF, YB = -2.83, 2.05                # inner faces of front and back walls (0.16 m wall thickness)

# Three units inside des_stwnmotel03:
#   Room 101 (Bay 1, courtyard north-center): outer x = -7.055..-1.367
R1_X0, R1_X1 = -6.90, -1.48         # 5.42 m wide x 4.88 m deep
#   Room 102 (Bay 2, courtyard south-center): outer x = -1.367..+4.312
R2_X0, R2_X1 = -1.26, 4.16          # 5.42 m wide x 4.88 m deep
#   Tiny Office (south street-end of Bay 3): outer x = +6.62..+10.000
OF_X0, OF_X1 = 6.74, 9.84           # 3.10 m wide x 4.88 m deep (15.1 m^2)

# Exact painted door and window bounds measured from des_motelwall1 & des_motelwall2:
DOOR_101_RAW = (-2.834, -1.678, 2.156)
DOOR_101_C = -2.256
DOOR_101 = (DOOR_101_C - 0.445, DOOR_101_C + 0.445, F + 2.06)   # 0.89 x 2.06 clear opening (3 cm overlap by 0.95 x 2.10 leaf)

DOOR_102_RAW = (-1.057, 0.097, 2.156)
DOOR_102_C = -0.480
DOOR_102 = (DOOR_102_C - 0.445, DOOR_102_C + 0.445, F + 2.06)   # 0.89 x 2.06 clear opening (3 cm overlap by 0.95 x 2.10 leaf)

DOOR_OF_RAW = (0.863, 1.925, 2.156)
DOOR_OF_C = 1.394
DOOR_OF = (DOOR_OF_C - 0.445, DOOR_OF_C + 0.445, F + 2.06)      # 0.89 x 2.06 clear opening (3 cm overlap by 0.95 x 2.10 leaf)

SILL_F, HEAD_F = 1.023, 2.137       # front double windows (des_motelwall2)
SILL_B, HEAD_B = 1.043, 2.137       # back & courtyard twin windows (des_motelwall1)

R1_WIN_F = (-5.678, -3.412)
R1_WIN_B = ((-5.233, -4.078), (-3.456, -2.300))

R2_WIN_F = (0.674, 2.937)
R2_WIN_B = ((-0.480, 0.674), (1.295, 2.449))

OF_WIN_E = (-1.750, 0.332)          # street-end double window (des_motelwall2)
OF_WIN_F = (7.023, 8.178)           # courtyard side window (des_motelwall1)
OF_WIN_B = (6.979, 8.134)           # back side window (des_motelwall1)

GLASS_F = Y_OUT_F + 0.08
GLASS_B = Y_OUT_B - 0.08
GLASS_E = X_OUT_E - 0.08

# ---------------------------------------------------------------------------------------------------- textures
# Warm cream popcorn / acoustic plaster ceiling (authentic 1992 desert motel, avoids office drop-grid look)
_crng = np.random.RandomState(41)
ceil_arr = np.zeros((128, 128, 3), float)
ceil_arr[:, :] = (232, 224, 206)
ceil_arr += _crng.normal(0, 8, (128, 128, 1))
_c_soft = np.asarray(Image.fromarray(np.clip(_crng.normal(128, 26, (32, 32)), 0, 255).astype(np.uint8))
                     .resize((128, 128), Image.Resampling.BILINEAR), float)[:, :, None] - 128
ceil_arr += _c_soft * 0.22
CEIL_T = p.texture('mc_ceil', Image.fromarray(np.clip(ceil_arr, 0, 255).astype(np.uint8)), plain=True)


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# Palette echoing des_stwnmotel03's sand stucco and faded desert teal trim
SAND = (224, 206, 178)
TEAL = (76, 134, 140)
TEAL_DARK = (48, 92, 98)
TEAL_TRIM = (88, 148, 152)
RUST = (158, 78, 52)
OCHRE = (198, 146, 78)
SAGE = (106, 132, 96)
CREAM = (242, 234, 212)
INK = (40, 32, 26)
WALNUT = (118, 78, 48)
WALNUT_LT = (162, 118, 76)
STEEL = sets.STEEL
DARK = (44, 42, 40)

rng = np.random.RandomState(42)

# Rough sand-coloured stucco wall texture
stucco = np.zeros((128, 128, 3), float)
stucco[:, :] = (212, 192, 162)
fine = rng.normal(0, 7, (128, 128, 1))
coarse = np.asarray(Image.fromarray(np.clip(rng.normal(128, 28, (32, 32)), 0, 255).astype(np.uint8))
                    .resize((128, 128), Image.Resampling.BILINEAR), float)[:, :, None] - 128
stucco += fine + coarse * 0.25
STUCCO_T = p.texture('mc_stucco', Image.fromarray(np.clip(stucco, 0, 255).astype(np.uint8)), plain=True)

# Brown shag carpet (Room 101 warm brown, Room 102 darker cocoa brown)
def make_shag(name, base, seed):
    r = np.random.RandomState(seed)
    arr = np.zeros((128, 128, 3), float)
    arr[:, :] = base
    # Dense looping tuft pattern so it reads unambiguously as indoor shag carpet, never dirt
    for y in range(0, 128, 2):
        for x in range(0, 128, 2):
            v = r.uniform(-22, 18)
            arr[y:y + 2, x:x + 2] += (v, v * 0.88, v * 0.72)
    # Subtle woven directional streaks
    streaks = r.normal(0, 5, (128, 1, 1))
    arr += streaks
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


SHAG1_T = make_shag('mc_shag1', (112, 76, 48), 101)
SHAG2_T = make_shag('mc_shag2', (92, 62, 42), 102)

# Worn office linoleum tile (warm desert cream & muted terracotta check)
tile = Image.new('RGB', (128, 128), (218, 206, 180))
dt = ImageDraw.Draw(tile)
dt.rectangle((0, 0, 63, 63), fill=(176, 128, 96))
dt.rectangle((64, 64, 127, 127), fill=(176, 128, 96))
for g in (0, 63, 64, 127):
    dt.line((0, g, 127, g), fill=(120, 106, 88))
    dt.line((g, 0, g, 127), fill=(120, 106, 88))
t_arr = np.asarray(tile, float) + np.random.RandomState(103).normal(0, 6, (128, 128, 1))
OFFICE_TILE_T = p.texture('mc_tile', Image.fromarray(np.clip(t_arr, 0, 255).astype(np.uint8)), plain=True)

# Pale turquoise & cream ceramic splashback tile for vanity sinks
btile = Image.new('RGB', (128, 128), (222, 224, 214))
dbt = ImageDraw.Draw(btile)
for row in range(8):
    for col in range(8):
        if (row + col) % 2 == 0:
            dbt.rectangle((col * 16 + 1, row * 16 + 1, col * 16 + 14, row * 16 + 14), fill=(158, 194, 190))
        else:
            dbt.rectangle((col * 16 + 1, row * 16 + 1, col * 16 + 14, row * 16 + 14), fill=(228, 226, 214))
bt_arr = np.asarray(btile, float) + np.random.RandomState(104).normal(0, 4, (128, 128, 1))
BATH_TILE_T = p.texture('mc_bath_tile', Image.fromarray(np.clip(bt_arr, 0, 255).astype(np.uint8)), plain=True)

# Worn walnut laminate wood
w_rng = np.random.RandomState(105)
wood_arr = np.zeros((128, 128, 3), float)
wood_arr[:, :] = (138, 92, 56)
for y in range(128):
    grain = math.sin(y * 0.25) * 8 + math.sin(y * 0.08) * 6 + w_rng.normal(0, 3)
    wood_arr[y, :] += (grain, grain * 0.72, grain * 0.45)
WOOD_T = p.texture('mc_wood', Image.fromarray(np.clip(wood_arr, 0, 255).astype(np.uint8)), plain=True)

# Ribbed doormat
mat = Image.new('RGB', (64, 64), (72, 52, 36))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(42, 30, 20))
MAT_T = p.texture('mc_mat', mat, plain=True)

# Cactus-print bedspreads (two distinct retro 1992 southwestern quilts!)
def make_cactus_quilt(name, bg, stripe, cactus_col, flower_col, seed):
    img = Image.new('RGB', (256, 256), bg)
    d = ImageDraw.Draw(img)
    # Woven horizontal southwestern bands
    for y in (18, 92, 166, 232):
        d.rectangle((0, y, 255, y + 6), fill=stripe)
    # Repeating saguaro cacti & prickly pears
    r = np.random.RandomState(seed)
    for row in range(3):
        for col in range(3):
            cx = 42 + col * 86 + (16 if row % 2 else 0) - (20 if col == 2 and row % 2 else 0)
            cy = 58 + row * 80
            # Main trunk
            d.rounded_rectangle((cx - 7, cy - 26, cx + 7, cy + 20), radius=6, fill=cactus_col)
            # Left arm
            d.rounded_rectangle((cx - 21, cy - 12, cx - 7, cy - 2), radius=4, fill=cactus_col)
            d.rounded_rectangle((cx - 21, cy - 24, cx - 12, cy - 2), radius=4, fill=cactus_col)
            # Right arm
            d.rounded_rectangle((cx + 7, cy - 8, cx + 21, cy + 2), radius=4, fill=cactus_col)
            d.rounded_rectangle((cx + 12, cy - 18, cx + 21, cy + 2), radius=4, fill=cactus_col)
            # Small desert blossom
            d.ellipse((cx - 4, cy - 30, cx + 4, cy - 22), fill=flower_col)
            # Subtle spine ticks
            for sy in range(cy - 20, cy + 16, 8):
                d.point((cx - 3, sy), fill=bg)
                d.point((cx + 3, sy + 2), fill=bg)
    # Quilt diamond stitching lines
    for i in range(-256, 512, 32):
        d.line((i, 0, i + 256, 256), fill=tuple(max(0, c - 14) for c in bg), width=1)
        d.line((i + 256, 0, i, 256), fill=tuple(max(0, c - 14) for c in bg), width=1)
    arr = np.asarray(img, float) + r.normal(0, 5, (256, 256, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


CACTUS1_T = make_cactus_quilt('mc_cactus1', (222, 198, 162), (164, 86, 56), (78, 122, 82), (218, 96, 74), 201)
CACTUS2_T = make_cactus_quilt('mc_cactus2', (198, 208, 182), (186, 134, 68), (62, 108, 92), (222, 146, 62), 202)

# Paintings of a coyote (two distinct southwestern desert canvases!)
def draw_coyote_silhouette(d, x0, y0, s, col, howling=True):
    if howling:
        # Seated desert coyote howling upward to the left
        body = [
            (x0 - 0.10 * s, y0 + 0.42 * s), (x0 + 0.20 * s, y0 + 0.42 * s),
            (x0 + 0.18 * s, y0 + 0.20 * s), (x0 + 0.10 * s, y0 - 0.02 * s),
            (x0 + 0.02 * s, y0 - 0.18 * s),
            # Neck & tilted howling head
            (x0 - 0.06 * s, y0 - 0.34 * s), (x0 - 0.18 * s, y0 - 0.46 * s),
            (x0 - 0.22 * s, y0 - 0.42 * s), (x0 - 0.12 * s, y0 - 0.28 * s),
            (x0 - 0.14 * s, y0 - 0.37 * s), (x0 - 0.08 * s, y0 - 0.24 * s),
            (x0 - 0.04 * s, y0 - 0.08 * s), (x0 - 0.14 * s, y0 + 0.16 * s),
            (x0 - 0.16 * s, y0 + 0.42 * s),
        ]
        tail = [
            (x0 + 0.18 * s, y0 + 0.34 * s), (x0 + 0.38 * s, y0 + 0.44 * s),
            (x0 + 0.44 * s, y0 + 0.41 * s), (x0 + 0.30 * s, y0 + 0.28 * s),
        ]
        d.polygon(body, fill=col)
        d.polygon(tail, fill=col)
    else:
        # Coyote standing on a rocky ridge looking right
        body = [
            (x0 - 0.36 * s, y0 + 0.02 * s), (x0 + 0.18 * s, y0 - 0.04 * s),
            (x0 + 0.28 * s, y0 - 0.22 * s), (x0 + 0.38 * s, y0 - 0.24 * s),
            (x0 + 0.48 * s, y0 - 0.16 * s), (x0 + 0.34 * s, y0 - 0.10 * s),
            (x0 + 0.26 * s, y0 + 0.08 * s), (x0 + 0.24 * s, y0 + 0.38 * s),
            (x0 + 0.16 * s, y0 + 0.38 * s), (x0 + 0.14 * s, y0 + 0.14 * s),
            (x0 - 0.18 * s, y0 + 0.14 * s), (x0 - 0.26 * s, y0 + 0.38 * s),
            (x0 - 0.34 * s, y0 + 0.38 * s), (x0 - 0.32 * s, y0 + 0.12 * s),
            (x0 - 0.56 * s, y0 + 0.22 * s), (x0 - 0.52 * s, y0 + 0.08 * s),
        ]
        ear = [(x0 + 0.25 * s, y0 - 0.21 * s), (x0 + 0.27 * s, y0 - 0.34 * s), (x0 + 0.32 * s, y0 - 0.23 * s)]
        d.polygon(body, fill=col)
        d.polygon(ear, fill=col)


# Painting 1: Moonlit dusk howling coyote over purple-rust mesas (Room 101)
c1 = Image.new('RGB', (384, 256), (48, 52, 86))
dc1 = ImageDraw.Draw(c1)
for y in range(256):
    t = y / 255.0
    col = (
        int(42 + 150 * t ** 1.4),
        int(50 + 82 * t ** 1.2),
        int(92 + 12 * (1 - t)),
    )
    dc1.line((0, y, 383, y), fill=col)
# Big pale desert moon
dc1.ellipse((74, 28, 152, 106), fill=(246, 232, 188))
dc1.ellipse((86, 36, 146, 98), fill=(248, 238, 202))
# Distant mesas
dc1.polygon([(0, 178), (58, 178), (74, 134), (156, 134), (178, 168), (240, 168), (262, 126), (344, 126), (362, 166), (384, 166), (384, 256), (0, 256)], fill=(122, 68, 58))
dc1.polygon([(0, 198), (110, 190), (195, 178), (275, 196), (384, 190), (384, 256), (0, 256)], fill=(78, 44, 38))
# Saguaro cactus silhouette
dc1.rounded_rectangle((306, 124, 322, 224), radius=7, fill=(38, 26, 24))
dc1.rounded_rectangle((288, 150, 308, 164), radius=5, fill=(38, 26, 24))
dc1.rounded_rectangle((288, 130, 300, 164), radius=5, fill=(38, 26, 24))
dc1.rounded_rectangle((320, 162, 338, 176), radius=5, fill=(38, 26, 24))
dc1.rounded_rectangle((326, 140, 338, 176), radius=5, fill=(38, 26, 24))
# Foreground rock & howling coyote
dc1.polygon([(0, 224), (110, 204), (240, 212), (288, 256), (0, 256)], fill=(34, 24, 22))
draw_coyote_silhouette(dc1, 168, 166, 98, (24, 18, 18), howling=True)
c1_arr = np.asarray(c1, float) + np.random.RandomState(211).normal(0, 4.5, (256, 384, 1))
COYOTE1_T = p.texture('mc_coyote1', Image.fromarray(np.clip(c1_arr, 0, 255).astype(np.uint8)).resize((512, 256), Image.Resampling.LANCZOS))

# Painting 2: Warm desert sunrise coyote on red-rock ridge (Room 102)
c2 = Image.new('RGB', (384, 256), (222, 138, 76))
dc2 = ImageDraw.Draw(c2)
for y in range(256):
    t = y / 255.0
    col = (
        int(98 + 142 * t ** 0.7),
        int(132 + 52 * math.sin(t * 2.2) - 42 * t),
        int(156 - 92 * t),
    )
    dc2.line((0, y, 383, y), fill=col)
# Rising orange desert sun
dc2.ellipse((238, 74, 336, 172), fill=(248, 206, 118))
# Distant red buttes
dc2.polygon([(0, 176), (82, 172), (104, 128), (186, 128), (208, 168), (384, 168), (384, 256), (0, 256)], fill=(166, 92, 58))
dc2.polygon([(0, 200), (140, 188), (248, 198), (384, 182), (384, 256), (0, 256)], fill=(116, 62, 42))
# Left saguaro
dc2.rounded_rectangle((62, 118, 78, 232), radius=7, fill=(56, 38, 30))
dc2.rounded_rectangle((44, 146, 64, 158), radius=5, fill=(56, 38, 30))
dc2.rounded_rectangle((44, 126, 56, 158), radius=5, fill=(56, 38, 30))
# Foreground ridge & trotting coyote
dc2.polygon([(92, 256), (138, 210), (318, 204), (384, 232), (384, 256)], fill=(52, 32, 24))
draw_coyote_silhouette(dc2, 212, 170, 96, (38, 24, 18), howling=False)
c2_arr = np.asarray(c2, float) + np.random.RandomState(212).normal(0, 4.5, (256, 384, 1))
COYOTE2_T = p.texture('mc_coyote2', Image.fromarray(np.clip(c2_arr, 0, 255).astype(np.uint8)).resize((512, 256), Image.Resampling.LANCZOS))

# Glowing slightly-fuzzy 1992 CRT television screen
tv_arr = np.zeros((128, 256, 3), float)
tv_rng = np.random.RandomState(220)
for y in range(128):
    # Subtle faint desert horizon broadcast / grey-blue static hum
    glow = 0.72 if y % 3 else 1.0
    if y < 68:
        base = (88, 112, 142)
    else:
        base = (102, 92, 82)
    tv_arr[y, :] = np.array(base) * glow
tv_arr += tv_rng.normal(0, 26, (128, 256, 1))
tv_img = Image.fromarray(np.clip(tv_arr, 0, 255).astype(np.uint8))
dtv = ImageDraw.Draw(tv_img)
dtv.rectangle((0, 0, 255, 127), outline=(28, 30, 32), width=6)
dtv.text((216, 110), 'CH 07', font=font(14, 'arialbd'), fill=(182, 238, 168), anchor='mm')
TV_T = p.texture('mc_tv', tv_img)

# Yellowed humming wall air conditioner grille & dials
ac = Image.new('RGB', (256, 128), (218, 212, 194))
dac = ImageDraw.Draw(ac)
dac.rectangle((10, 12, 186, 116), fill=(68, 66, 60), outline=(146, 140, 126), width=3)
for y in range(18, 112, 8):
    dac.rectangle((14, y, 182, y + 4), fill=(188, 182, 166))
dac.rectangle((196, 14, 244, 114), fill=(198, 192, 174), outline=(142, 136, 122), width=2)
dac.ellipse((206, 26, 234, 54), fill=(86, 84, 78))
dac.line((220, 40, 230, 30), fill=CREAM, width=3)
dac.ellipse((206, 66, 234, 94), fill=(86, 84, 78))
dac.line((220, 80, 210, 74), fill=CREAM, width=3)
dac.text((220, 105), 'COOL', font=font(10, 'arialbd'), fill=TEAL_DARK, anchor='mm')
AC_T = p.texture('mc_ac', ac)

# Office wooden key rack (101 & 102 checked out — empty hooks!)
kr = Image.new('RGB', (256, 256), (124, 82, 50))
dkr = ImageDraw.Draw(kr)
dkr.rectangle((6, 6, 249, 249), outline=(74, 48, 28), width=4)
dkr.text((128, 28), 'ROOM KEYS', font=font(20, 'arialbd'), fill=CREAM, anchor='mm')
for r_idx, row_nums in enumerate(((101, 102, 103, 104), (105, 106, 107, 108))):
    y = 82 + r_idx * 90
    for c_idx, num in enumerate(row_nums):
        x = 38 + c_idx * 60
        dkr.text((x, y - 18), str(num), font=font(14, 'arialbd'), fill=(232, 216, 176), anchor='mm')
        dkr.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(214, 178, 86))
        if num not in (101, 102):
            # Diamond plastic motel key fob hanging down
            dkr.polygon([(x, y + 8), (x + 14, y + 32), (x, y + 54), (x - 14, y + 32)], fill=TEAL if num % 2 else RUST)
            dkr.text((x, y + 32), str(num), font=font(10, 'arialbd'), fill=CREAM, anchor='mm')
KEYS_T = p.texture('mc_keys', kr)

# Glowing retro "VACANCY" window sign (visible from the street!)
vac = Image.new('RGB', (512, 128), (28, 52, 56))
dv = ImageDraw.Draw(vac)
dv.rectangle((6, 6, 505, 121), outline=(242, 86, 66), width=8)
dv.text((256, 64), 'VACANCY', font=font(78, 'arialbd'), fill=(255, 102, 74), anchor='mm')
VAC_T = p.texture('mc_vacancy', vac)

# Exterior signs matching des_motelsigns2 teal & cream palette
def sign(name, size, bg, texts, border=None, face='arialbd'):
    w, h = size
    img = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 26))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.86 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


OFFICE_SIGN_T = sign('mc_office', (512, 128), TEAL, [(0.5, 'OFFICE', .64, CREAM)], border=CREAM)
NUM101_T = sign('mc_num101', (256, 128), CREAM, [(0.5, '101', .66, TEAL_DARK)], border=TEAL_DARK)
NUM102_T = sign('mc_num102', (256, 128), CREAM, [(0.5, '102', .66, TEAL_DARK)], border=TEAL_DARK)

# Rate sheet / notice & 1992 calendar
NOTICE_T = sign('mc_notice', (256, 256), CREAM, [
    (0.16, 'U GET INN MOTEL', .11, TEAL_DARK),
    (0.32, 'CHECK-OUT 11:00 AM', .095, RUST),
    (0.49, 'ICE BUCKETS IN OFFICE', .08, INK),
    (0.64, 'KEEP TV CHAIN ON', .08, INK),
    (0.79, 'FORT CARSON, SA', .08, TEAL_DARK),
], border=TEAL)

RATES_T = sign('mc_rates', (256, 256), CREAM, [
    (0.16, 'RATES', .18, TEAL_DARK),
    (0.38, 'SINGLE   $28.00', .105, INK),
    (0.54, 'DOUBLE   $34.00', .105, INK),
    (0.70, 'WEEKLY  $145.00', .095, RUST),
    (0.86, 'CASH ONLY - NO PETS', .08, TEAL_DARK),
], border=RUST)

cal = Image.new('RGB', (256, 256), CREAM)
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 72), fill=RUST)
dc.text((128, 28), 'FORT CARSON', font=font(22, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 54), 'AUGUST 1992', font=font(17, 'arialbd'), fill=(246, 224, 152), anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 92), ch, font=font(14, 'arialbd'), fill=RUST if i == 0 else TEAL_DARK, anchor='mm')
dc.line((10, 105, 246, 105), fill=(176, 166, 148), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 14:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=RUST, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=WALNUT, width=4)
CAL_T = p.texture('mc_cal', cal)

# Folded open desert road map texture (for table/dresser prop)
rmap = pictures.state_map((-600, 700), (600, 1800), (256, 256))
RMAP_T = p.texture('mc_roadmap', rmap)

# ---------------------------------------------------------------------------------------------------- room shells
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, STUCCO_T, (244, 232, 212), 1.4)
            z = max(z, g1)
    # Faded teal wooden skirting board & simple cream ceiling trim
    for z0, z1, col, thick in ((F, F + 0.10, TEAL_DARK, 0.02), (H - 0.06, H, (226, 218, 200), 0.02)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, STUCCO_T, col)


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


# --- Floors & ceilings (5.2 cm above s_bit_03 pavement at z=0.008) ---
# Room 101: brown shag carpet + tile threshold under door
flat(R1_X0, YF, R1_X1, YB, F, True, SHAG1_T, 0.90)
flat(DOOR_101_RAW[0], Y_OUT_F - 0.02, DOOR_101_RAW[1], YF + 0.01, F, True, OFFICE_TILE_T, 0.80)
flat(R1_X0, YF, R1_X1, YB, H, False, CEIL_T, 1.4, light=1.08)
m.solid((R1_X0 - 0.10, Y_OUT_F, F - 0.10), (R1_X1 + 0.10, Y_OUT_B, F))

# Room 102: darker cocoa shag carpet + tile threshold under door
flat(R2_X0, YF, R2_X1, YB, F, True, SHAG2_T, 0.90)
flat(DOOR_102_RAW[0], Y_OUT_F - 0.02, DOOR_102_RAW[1], YF + 0.01, F, True, OFFICE_TILE_T, 0.80)
flat(R2_X0, YF, R2_X1, YB, H, False, CEIL_T, 1.4, light=1.08)
m.solid((R2_X0 - 0.10, Y_OUT_F, F - 0.10), (R2_X1 + 0.10, Y_OUT_B, F))

# Tiny Office: desert terracotta & cream linoleum tile + threshold
flat(OF_X0, YF, OF_X1, YB, F, True, OFFICE_TILE_T, 0.80)
flat(OF_X1 - 0.01, DOOR_OF_RAW[0], X_OUT_E + 0.02, DOOR_OF_RAW[1], F, True, OFFICE_TILE_T, 0.80)
flat(OF_X0, YF, OF_X1, YB, H, False, CEIL_T, 1.4, light=1.10)
m.solid((OF_X0 - 0.10, Y_OUT_F, F - 0.10), (X_OUT_E, Y_OUT_B, F))

# Walls of Room 101
r1_f_holes = [(R1_WIN_F[0], R1_WIN_F[1], SILL_F, HEAD_F), (DOOR_101[0], DOOR_101[1], F, DOOR_101[2])]
r1_b_holes = [(a, b, SILL_B, HEAD_B) for a, b in R1_WIN_B]
wall(1, YF, R1_X0, R1_X1, 1, r1_f_holes)
wall(1, YB, R1_X0, R1_X1, -1, r1_b_holes)
wall(0, R1_X0, YF, YB, 1)
wall(0, R1_X1, YF, YB, -1)
solid_wall(1, YF, R1_X0, R1_X1, -1, r1_f_holes)
solid_wall(1, YB, R1_X0, R1_X1, 1, r1_b_holes)
solid_wall(0, R1_X0, YF, YB, -1)
solid_wall(0, R1_X1, YF, YB, 1)

# Walls of Room 102
r2_f_holes = [(DOOR_102[0], DOOR_102[1], F, DOOR_102[2]), (R2_WIN_F[0], R2_WIN_F[1], SILL_F, HEAD_F)]
r2_b_holes = [(a, b, SILL_B, HEAD_B) for a, b in R2_WIN_B]
wall(1, YF, R2_X0, R2_X1, 1, r2_f_holes)
wall(1, YB, R2_X0, R2_X1, -1, r2_b_holes)
wall(0, R2_X0, YF, YB, 1)
wall(0, R2_X1, YF, YB, -1)
solid_wall(1, YF, R2_X0, R2_X1, -1, r2_f_holes)
solid_wall(1, YB, R2_X0, R2_X1, 1, r2_b_holes)
solid_wall(0, R2_X0, YF, YB, -1)
solid_wall(0, R2_X1, YF, YB, 1)

# Walls of Tiny Office
of_e_holes = [(OF_WIN_E[0], OF_WIN_E[1], SILL_F, HEAD_F), (DOOR_OF[0], DOOR_OF[1], F, DOOR_OF[2])]
of_f_holes = [(OF_WIN_F[0], OF_WIN_F[1], SILL_B, HEAD_B)]
of_b_holes = [(OF_WIN_B[0], OF_WIN_B[1], SILL_B, HEAD_B)]
wall(0, OF_X1, YF, YB, -1, of_e_holes)
wall(1, YF, OF_X0, OF_X1, 1, of_f_holes)
wall(1, YB, OF_X0, OF_X1, -1, of_b_holes)
wall(0, OF_X0, YF, YB, 1)
solid_wall(0, OF_X1, YF, YB, 1, of_e_holes)
solid_wall(1, YF, OF_X0, OF_X1, -1, of_f_holes)
solid_wall(1, YB, OF_X0, OF_X1, 1, of_b_holes)
solid_wall(0, OF_X0, YF, YB, -1)

m.make()

# ---------------------------------------------------------------------------------------------------- windows, drapes & door jambs
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, z0, z1, pane_at, inner, inside_dir, drapes=True, cloth_col=(82, 134, 136)):
    def box(u0, u1, w0, w1, deep=0.032, at=pane_at, colour=TEAL_DARK):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, STUCCO_T, colour)

    # Teal frame echoing des_motelwall1 / des_motelwall2 outside
    box(a0, a1, z0, z0 + 0.045)
    box(a0, a1, z1 - 0.045, z1)
    box(a0, a0 + 0.045, z0, z1)
    box(a1 - 0.045, a1, z0, z1)
    # Center mullion for wide double windows
    if a1 - a0 > 1.7:
        mid = (a0 + a1) / 2
        box(mid - 0.025, mid + 0.025, z0, z1)
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (inside_dir, 0, 0) if axis == 0 else (0, inside_dir, 0)
    glass.mesh.face(q, normal, 'a51_glass', (218, 228, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    # Interior wooden windowsill
    low, high = [0, 0, z0 - 0.035], [0, 0, z0 + 0.008]
    low[axis], high[axis] = sorted((inner, inner + 0.06 * inside_dir))
    low[1 - axis], high[1 - axis] = a0 - 0.04, a1 + 0.04
    frames.mesh.box(low, high, WOOD_T, (212, 184, 150))
    # Simple gathered motel drapes flanking the window (never crossing the glass!)
    if drapes:
        rod_lo, rod_hi = [0, 0, z1 + 0.05], [0, 0, z1 + 0.08]
        rod_lo[axis], rod_hi[axis] = sorted((inner + 0.04 * inside_dir, inner + 0.09 * inside_dir))
        rod_lo[1 - axis], rod_hi[1 - axis] = a0 - 0.24, a1 + 0.24
        frames.mesh.box(rod_lo, rod_hi, STEEL, (166, 154, 132))
        for da0, da1 in ((a0 - 0.22, a0 + 0.04), (a1 - 0.04, a1 + 0.22)):
            for pleat in range(3):
                pu0 = da0 + (da1 - da0) * pleat / 3
                pu1 = da0 + (da1 - da0) * (pleat + 1) / 3
                depth = 0.09 if pleat % 2 else 0.05
                plo, phi = [0, 0, z0 - 0.14], [0, 0, z1 + 0.06]
                plo[axis], phi[axis] = sorted((inner + 0.01 * inside_dir, inner + depth * inside_dir))
                plo[1 - axis], phi[1 - axis] = pu0, pu1
                c_mod = tuple(min(255, max(0, c + (12 if pleat % 2 else -10))) for c in cloth_col)
                frames.mesh.box(plo, phi, STUCCO_T, c_mod)


# Room 101 windows (muted teal drapes)
build_window(1, R1_WIN_F[0], R1_WIN_F[1], SILL_F, HEAD_F, GLASS_F, YF, 1, cloth_col=(82, 134, 136))
for a, b in R1_WIN_B:
    build_window(1, a, b, SILL_B, HEAD_B, GLASS_B, YB, -1, cloth_col=(82, 134, 136))

# Room 102 windows (warm rust/terracotta drapes so the two rooms feel distinct)
build_window(1, R2_WIN_F[0], R2_WIN_F[1], SILL_F, HEAD_F, GLASS_F, YF, 1, cloth_col=(162, 92, 66))
for a, b in R2_WIN_B:
    build_window(1, a, b, SILL_B, HEAD_B, GLASS_B, YB, -1, cloth_col=(162, 92, 66))

# Tiny Office windows (simple venetian/slim teal side trim)
build_window(0, OF_WIN_E[0], OF_WIN_E[1], SILL_F, HEAD_F, GLASS_E, OF_X1, -1, drapes=False)
build_window(1, OF_WIN_F[0], OF_WIN_F[1], SILL_B, HEAD_B, GLASS_F, YF, 1, drapes=False)
build_window(1, OF_WIN_B[0], OF_WIN_B[1], SILL_B, HEAD_B, GLASS_B, YB, -1, drapes=False)

# Teal painted jambs filling the exact difference between raw painted doors and the 0.95 x 2.10 m door leaves
def door_jamb_y(raw, door, y_out, y_in):
    frames.mesh.box((raw[0] - 0.01, y_out + 0.005, 0.005), (door[0], y_in - 0.015, raw[2] + 0.01), STUCCO_T, TEAL_TRIM, solid=True)
    frames.mesh.box((door[1], y_out + 0.005, 0.005), (raw[1] + 0.01, y_in - 0.015, raw[2] + 0.01), STUCCO_T, TEAL_TRIM, solid=True)
    frames.mesh.box((door[0], y_out + 0.005, door[2]), (door[1], y_in - 0.015, raw[2] + 0.01), STUCCO_T, TEAL_TRIM, solid=True)


door_jamb_y(DOOR_101_RAW, DOOR_101, Y_OUT_F, YF)
door_jamb_y(DOOR_102_RAW, DOOR_102, Y_OUT_F, YF)
frames.mesh.box((OF_X1 + 0.015, DOOR_OF_RAW[0] - 0.01, 0.005), (X_OUT_E - 0.005, DOOR_OF[0], DOOR_OF_RAW[2] + 0.01), STUCCO_T, TEAL_TRIM, solid=True)
frames.mesh.box((OF_X1 + 0.015, DOOR_OF[1], 0.005), (X_OUT_E - 0.005, DOOR_OF_RAW[1] + 0.01, DOOR_OF_RAW[2] + 0.01), STUCCO_T, TEAL_TRIM, solid=True)
frames.mesh.box((OF_X1 + 0.015, DOOR_OF[0], DOOR_OF[2]), (X_OUT_E - 0.005, DOOR_OF[1], DOOR_OF_RAW[2] + 0.01), STUCCO_T, TEAL_TRIM, solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging doors centered cleanly so 0.95 x 2.10 leaves overlap the 0.89 x 2.06 openings by 3 cm on left, right, and top!
door_101 = p.door('panel', (DOOR_101_C - 0.475, Y_OUT_F + 0.08, F), 0)
door_102 = p.door('panel', (DOOR_102_C - 0.475, Y_OUT_F + 0.08, F), 0)
door_of = p.door('glass', (X_OUT_E - 0.08, DOOR_OF_C - 0.475, F), 90)

# Exterior signs ("OFFICE" over street door, "101" and "102" plaques above courtyard doors)
def ext_plaque(tex_name, w, h, z0, at, facing_deg):
    s_ = sets.Set(p, 'ext_' + tex_name, at, facing_deg, 1)
    # In Set local coords, front is -y
    s_.mesh.box((-w / 2, -0.025, z0), (w / 2, 0.005, z0 + h), STUCCO_T, TEAL_DARK,
                faces={'y': dict(texture=tex_name, colour=(255, 255, 255), fit=True)})
    s_.mesh.make()


# Using p.wall_sign so exterior signs attach cleanly to the building wall
def build_wall_sign_y(tex_name, w, h, cx, z0, y_wall):
    sv = np.array([
        [cx - w / 2, y_wall - 0.025, z0], [cx + w / 2, y_wall - 0.025, z0],
        [cx + w / 2, y_wall - 0.025, z0 + h], [cx - w / 2, y_wall - 0.025, z0 + h],
        [cx - w / 2, y_wall + 0.005, z0], [cx + w / 2, y_wall + 0.005, z0],
        [cx + w / 2, y_wall + 0.005, z0 + h], [cx - w / 2, y_wall + 0.005, z0 + h],
    ], float)
    st = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
    smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
    suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
    sn = np.array([[0, -1, 0]] * 4 + [[0, 1, 0]] * 4, float)
    sday = np.full((8, 4), 255, np.uint8)
    smats = [dff.material(tex_name, (255, 255, 255, 255), (1.0, 0.0, 1.0)),
             dff.material(STUCCO_T, (*TEAL_DARK, 255), (1.0, 0.0, 1.0))]
    return dff.Part(sv, st, smat, smats, suv, sn, sday, sday)


p.wall_sign([
    build_wall_sign_y(NUM101_T, 0.34, 0.17, DOOR_101_C, 2.22, Y_OUT_F),
    build_wall_sign_y(NUM102_T, 0.34, 0.17, DOOR_102_C, 2.22, Y_OUT_F),
], (0, 0, 0))

_ow, _oh, _od = 1.06, 0.27, 0.03
_ov = np.array([
    [_od, -_ow / 2, 2.20], [_od, _ow / 2, 2.20], [_od, _ow / 2, 2.20 + _oh], [_od, -_ow / 2, 2.20 + _oh],
    [-0.005, -_ow / 2, 2.20], [-0.005, _ow / 2, 2.20], [-0.005, _ow / 2, 2.20 + _oh], [-0.005, -_ow / 2, 2.20 + _oh],
], float)
_ot = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_omat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_ouv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_on = np.array([[1, 0, 0]] * 4 + [[-1, 0, 0]] * 4, float)
_oday = np.full((8, 4), 255, np.uint8)
_omats = [dff.material(OFFICE_SIGN_T, (255, 255, 255, 255), (1.0, 0.0, 1.0)),
          dff.material(STUCCO_T, (*TEAL_DARK, 255), (1.0, 0.0, 1.0))]
p.wall_sign([dff.Part(_ov, _ot, _omat, _omats, _ouv, _on, _oday, _oday)], (X_OUT_E, DOOR_OF_C, 0))

# ---------------------------------------------------------------------------------------------------- cut des_stwnmotel03
vis_holes = [
    ((DOOR_101_RAW[0], Y_OUT_F - 0.03, 0.005), (DOOR_101_RAW[1], YF + 0.02, DOOR_101_RAW[2])),
    ((DOOR_102_RAW[0], Y_OUT_F - 0.03, 0.005), (DOOR_102_RAW[1], YF + 0.02, DOOR_102_RAW[2])),
    ((OF_X1 - 0.02, DOOR_OF_RAW[0], 0.005), (X_OUT_E + 0.03, DOOR_OF_RAW[1], DOOR_OF_RAW[2])),
    ((R1_WIN_F[0], Y_OUT_F - 0.03, SILL_F), (R1_WIN_F[1], YF + 0.02, HEAD_F)),
    ((R2_WIN_F[0], Y_OUT_F - 0.03, SILL_F), (R2_WIN_F[1], YF + 0.02, HEAD_F)),
    ((OF_WIN_E[0] if False else OF_X1 - 0.02, OF_WIN_E[0], SILL_F), (X_OUT_E + 0.03, OF_WIN_E[1], HEAD_F)),
    ((OF_WIN_F[0], Y_OUT_F - 0.03, SILL_B), (OF_WIN_F[1], YF + 0.02, HEAD_B)),
    ((OF_WIN_B[0], YB - 0.02, SILL_B), (OF_WIN_B[1], Y_OUT_B + 0.03, HEAD_B)),
]
vis_holes += [((a, YB - 0.02, SILL_B), (b, Y_OUT_B + 0.03, HEAD_B)) for a, b in (*R1_WIN_B, *R2_WIN_B)]

rooms_cut = [
    ((R1_X0 - 0.02, YF - 0.02, 0.01), (R1_X1 + 0.02, YB + 0.02, 2.50)),
    ((R2_X0 - 0.02, YF - 0.02, 0.01), (R2_X1 + 0.02, YB + 0.02, 2.50)),
    ((OF_X0 - 0.02, YF - 0.02, 0.01), (OF_X1 + 0.02, YB + 0.02, 2.50)),
]

parts = []
for q in B.parts:
    for low, high in rooms_cut + vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Add sand stucco reveals around every cut opening so walls look genuinely thick
ST_UV = 0.45
parts.append(cut.frame((DOOR_101_RAW[0], Y_OUT_F, 0.005), (DOOR_101_RAW[1], YF, DOOR_101_RAW[2]), 1, 'des_motelwall3', uv=ST_UV))
parts.append(cut.frame((DOOR_102_RAW[0], Y_OUT_F, 0.005), (DOOR_102_RAW[1], YF, DOOR_102_RAW[2]), 1, 'des_motelwall3', uv=ST_UV))
parts.append(cut.frame((OF_X1, DOOR_OF_RAW[0], 0.005), (X_OUT_E, DOOR_OF_RAW[1], DOOR_OF_RAW[2]), 0, 'des_motelwall3', uv=ST_UV))
parts.append(cut.frame((R1_WIN_F[0], Y_OUT_F, SILL_F), (R1_WIN_F[1], YF, HEAD_F), 1, 'des_motelwall3', uv=ST_UV))
parts.append(cut.frame((R2_WIN_F[0], Y_OUT_F, SILL_F), (R2_WIN_F[1], YF, HEAD_F), 1, 'des_motelwall3', uv=ST_UV))
parts.append(cut.frame((OF_X1, OF_WIN_E[0], SILL_F), (X_OUT_E, OF_WIN_E[1], HEAD_F), 0, 'des_motelwall3', uv=ST_UV))
parts.append(cut.frame((OF_WIN_F[0], Y_OUT_F, SILL_B), (OF_WIN_F[1], YF, HEAD_B), 1, 'des_motelwall3', uv=ST_UV))
parts.append(cut.frame((OF_WIN_B[0], YB, SILL_B), (OF_WIN_B[1], Y_OUT_B, HEAD_B), 1, 'des_motelwall3', uv=ST_UV))
for a, b in (*R1_WIN_B, *R2_WIN_B):
    parts.append(cut.frame((a, YB, SILL_B), (b, Y_OUT_B, HEAD_B), 1, 'des_motelwall3', uv=ST_UV))

# Cut the single large collision box ONLY in our 3 rooms and openings (second floor and unused bays remain solid)
solid = B.collision
for low, high in rooms_cut + vis_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- reusable desert motel props
def prop(number, x, y, facing, z=F, collide=True, spin=0):
    s = sets.Set(p, 'prop %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def build_motel_bed(at, facing, quilt_tex, coyote_tex, seed=0):
    """A full double desert motel bed (headboard against back wall, width 1.62 m, length 2.02 m) with
    cactus-print bedspread, rumpled pillows, folded throw blanket, nightstands, lamp, phone, and coyote painting."""
    s = sets.Set(p, 'motel bed %d' % seed, at, facing, seed)
    bm = s.mesh
    # In Set local frame: wall is at y=0, bed extends toward -y (into room).
    # Walnut headboard anchored on the wall
    bm.box((-0.86, -0.07, 0.14), (0.86, -0.01, 0.96), WOOD_T, (206, 178, 148))
    bm.box((-0.88, -0.085, 0.92), (0.88, -0.01, 0.99), WOOD_T, (152, 118, 86))
    # Box-spring base & short dark legs
    bm.box((-0.80, -2.02, 0.12), (0.80, -0.06, 0.34), STUCCO_T, (124, 98, 76))
    for lx in (-0.74, 0.70):
        for ly in (-1.94, -0.14):
            bm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.12), STEEL, (58, 56, 54))
    # Mattress topped with cactus-print bedspread draping slightly down the sides
    bm.box((-0.83, -2.05, 0.24), (0.83, -0.08, 0.56), quilt_tex, (255, 255, 255), tile=0.72)
    # Folded spare blanket draped across the foot of the bed (slightly off-square for a used feel!)
    bcol = (146, 78, 52) if seed % 2 == 0 else (72, 112, 108)
    bm.box((-0.845, -2.06, 0.50), (0.845, -1.56, 0.595), STUCCO_T, bcol)
    # Two pillows (one slightly angled/dented on the rumpled room)
    bm.box((-0.68, -0.52, 0.56), (-0.08, -0.16, 0.69), STUCCO_T, (238, 232, 218))
    bm.box((0.08, -0.50, 0.56), (0.68, -0.15, 0.68), STUCCO_T, (232, 224, 208))

    # Flanking nightstands
    for side in (-1, 1):
        nx = side * 1.16
        bm.box((nx - 0.24, -0.48, 0.0), (nx + 0.24, -0.02, 0.56), WOOD_T, (198, 168, 138))
        bm.box((nx - 0.26, -0.50, 0.54), (nx + 0.26, -0.01, 0.58), WOOD_T, (218, 192, 162))
        bm.box((nx - 0.20, -0.495, 0.30), (nx + 0.20, -0.475, 0.50), WOOD_T, (164, 128, 92))
        bm.box((nx - 0.05, -0.51, 0.39), (nx + 0.05, -0.49, 0.42), STEEL, (196, 174, 96))

    # Pleated motel bedside lamp on left nightstand (local -x)
    lx = -1.16
    bm.rod((lx, -0.24, 0.58), (lx, -0.24, 0.72), 0.075, STUCCO_T, (198, 146, 86), sides=10, end_radius=0.055)
    bm.rod((lx, -0.24, 0.72), (lx, -0.24, 0.86), 0.014, STEEL, (186, 162, 92), sides=6)
    bm.rod((lx, -0.24, 0.82), (lx, -0.24, 1.05), 0.145, STUCCO_T, (242, 232, 202), sides=12, end_radius=0.10)

    # Framed coyote painting centered right over the bed (z = 1.24 to 1.88)
    bm.box((-0.66, -0.045, 1.22), (0.66, -0.01, 1.94), WOOD_T, (112, 76, 46))
    bm.face([(-0.61, -0.052, 1.27), (0.61, -0.052, 1.27), (0.61, -0.052, 1.89), (-0.61, -0.052, 1.89)],
            (0, -1, 0), coyote_tex, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)

    bm.solid((-0.84, -2.06, 0), (0.84, 0, 0.62))
    bm.solid((-1.42, -0.50, 0), (-0.90, 0, 0.58))
    bm.solid((0.90, -0.50, 0), (1.42, 0, 0.58))
    s.occupies((-0.86, -2.08, 0), (0.86, 0, 1.08))
    s.occupies((-1.44, -0.52, 0), (-0.88, 0, 1.08))
    s.occupies((0.88, -0.52, 0), (1.44, 0, 0.85))
    bm.make()

    # Retro beige push-button motel telephone on the right nightstand
    rad = math.radians(facing)
    fx, fy = math.cos(rad), math.sin(rad)
    rx, ry = fy, -fx  # Set local +x in building coords (since front -y -> facing)
    tx = at[0] + rx * 1.16 + fx * 0.24
    ty = at[1] + ry * 1.16 + fy * 0.24
    sets.telephone(p, (tx, ty, F + 0.58), facing, (218, 206, 178), seed=seed + 10)


def build_chained_tv(at, facing, yaw_deg=0, seed=0):
    """A 1992 CRT motel television bolted to a high steel wall shelf with two diagonal security chains!"""
    s = sets.Set(p, 'chained tv %d' % seed, at, facing, seed)
    tm = s.mesh
    # Wall mounting plate & heavy steel shelf bracket projecting 0.48 m into room
    tm.box((-0.26, -0.03, 1.46), (0.26, -0.005, 1.72), STEEL, (64, 68, 72))
    tm.box((-0.30, -0.50, 1.56), (0.30, -0.01, 1.60), STEEL, (72, 76, 80))
    for bx in (-0.22, 0.22):
        tm.rod((bx, -0.03, 1.42), (bx, -0.44, 1.57), 0.016, STEEL, (58, 62, 66), sides=6)

    # Rotate TV chassis slightly toward the bed
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    cx, cy, cz = 0.0, -0.26, 1.60

    def rot(x, y, z):
        return (cx + x * ca - y * sa, cy + x * sa + y * ca, cz + z)

    # Wooden/dark plastic 1992 CRT TV box (0.52 w x 0.40 d x 0.40 h)
    c_verts = [
        (-0.26, -0.20, 0.0), (0.26, -0.20, 0.0), (0.26, 0.20, 0.0), (-0.26, 0.20, 0.0),
        (-0.26, -0.20, 0.40), (0.26, -0.20, 0.40), (0.26, 0.20, 0.40), (-0.26, 0.20, 0.40),
    ]
    rv = [rot(*v) for v in c_verts]
    # Draw six faces manually so rotated CRT looks crisp
    quads = [
        ([rv[0], rv[1], rv[5], rv[4]], (sa, -ca, 0)),       # front
        ([rv[2], rv[3], rv[7], rv[6]], (-sa, ca, 0)),       # back
        ([rv[3], rv[0], rv[4], rv[7]], (-ca, -sa, 0)),      # left
        ([rv[1], rv[2], rv[6], rv[5]], (ca, sa, 0)),        # right
        ([rv[4], rv[5], rv[6], rv[7]], (0, 0, 1)),          # top
        ([rv[3], rv[2], rv[1], rv[0]], (0, 0, -1)),         # bottom
    ]
    for q, n in quads:
        tm.face(q, n, WOOD_T, (86, 62, 44), 0.5)

    # Glowing CRT screen panel on front face (with buzzing static!)
    scr = [rot(-0.22, -0.206, 0.06), rot(0.14, -0.206, 0.06), rot(0.14, -0.206, 0.35), rot(-0.22, -0.206, 0.35)]
    tm.face(scr, (sa, -ca, 0), TV_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.45)
    # Channel knobs strip on right of screen
    for kz in (0.14, 0.24, 0.31):
        p0, p1 = rot(0.195, -0.206, kz), rot(0.195, -0.228, kz)
        tm.rod(p0, p1, 0.018, STEEL, (168, 170, 174), sides=8)
    # Rabbit-ears antenna on top of TV
    tm.rod(rot(0, 0.04, 0.40), rot(-0.24, 0.02, 0.72), 0.006, STEEL, (196, 200, 204), sides=5)
    tm.rod(rot(0, 0.04, 0.40), rot(0.22, 0.04, 0.70), 0.006, STEEL, (196, 200, 204), sides=5)

    # Security chains! Two bolted wall anchors + thicker segmented steel link chains right to the TV top corners
    for sx in (-1, 1):
        anchor = (sx * 0.42, -0.02, 2.22)
        target = rot(sx * 0.25, -0.14, 0.40)
        tm.rod((sx * 0.42, -0.004, 2.22), (sx * 0.42, -0.055, 2.22), 0.028, STEEL, (168, 172, 176), sides=8)
        n_links = 9
        for k in range(n_links):
            t0 = k / n_links
            t1 = (k + 0.90) / n_links
            q0 = tuple(anchor[i] + (target[i] - anchor[i]) * t0 for i in range(3))
            q1 = tuple(anchor[i] + (target[i] - anchor[i]) * t1 for i in range(3))
            tm.rod(q0, q1, 0.017 if k % 2 else 0.011, STEEL, (206, 210, 216), sides=6)

    # Bottom chain tether locking TV front to heavy steel shelf
    tm.rod(rot(0, -0.18, 0.0), (0.0, -0.40, 1.56), 0.013, STEEL, (192, 196, 202), sides=6)
    s.occupies((-0.44, -0.52, 1.40), (0.44, 0, 2.36))
    tm.make()


def build_ac_unit(at, facing, seed=0):
    """A humming yellowed window/wall air conditioner mounted beneath the window sill."""
    s = sets.Set(p, 'wall ac %d' % seed, at, facing, seed)
    am = s.mesh
    am.box((-0.36, -0.24, 0.32), (0.36, -0.01, 0.78), STUCCO_T, (206, 200, 182))
    am.box((-0.38, -0.26, 0.30), (0.38, -0.22, 0.80), STUCCO_T, (220, 214, 196))
    am.face([(-0.36, -0.266, 0.32), (0.36, -0.266, 0.32), (0.36, -0.266, 0.78), (-0.36, -0.266, 0.78)],
            (0, -1, 0), AC_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    # Wall steel support brackets beneath AC
    for bx in (-0.28, 0.28):
        am.box((bx - 0.02, -0.22, 0.20), (bx + 0.02, -0.01, 0.32), STEEL, (112, 114, 118))
    am.solid((-0.38, -0.26, 0.20), (0.38, 0, 0.80))
    s.occupies((-0.40, -0.28, 0), (0.40, 0, 0.82))
    am.make()


def build_dresser_with_ice(at, facing, seed=0, extra_bottle=False):
    """Low walnut motel dresser (0.76 m high, stays cleanly beneath the 0.98 m window sills!)
    topped with a motel ice bucket, tray, tongs, cups, and desert highway map."""
    s = sets.Set(p, 'dresser %d' % seed, at, facing, seed)
    dm = s.mesh
    dm.box((-0.78, -0.46, 0.10), (0.78, -0.02, 0.74), WOOD_T, (198, 168, 138))
    dm.box((-0.80, -0.48, 0.72), (0.80, -0.01, 0.76), WOOD_T, (218, 192, 162))
    for lx in (-0.72, 0.68):
        for ly in (-0.42, -0.08):
            dm.box((lx, ly, 0.0), (lx + 0.04, ly + 0.04, 0.10), STEEL, (54, 52, 50))
    for col_x in (-0.38, 0.38):
        for z0 in (0.16, 0.36, 0.56):
            dm.box((col_x - 0.33, -0.475, z0), (col_x + 0.33, -0.455, z0 + 0.15), WOOD_T, (164, 128, 92))
            dm.box((col_x - 0.07, -0.49, z0 + 0.065), (col_x + 0.07, -0.47, z0 + 0.09), STEEL, (196, 174, 96))

    # Motel tray + classic cylindrical insulated ice bucket (lid beside it, ice cubes & tongs!)
    dm.box((-0.44, -0.36, 0.76), (0.04, -0.08, 0.778), STEEL, (64, 56, 50))
    dm.rod((-0.26, -0.22, 0.778), (-0.26, -0.22, 0.945), 0.098, STEEL, (196, 202, 208), sides=14)
    dm.rod((-0.26, -0.22, 0.935), (-0.26, -0.22, 0.960), 0.104, STEEL, (76, 82, 88), sides=14)
    dm.rod((-0.26, -0.22, 0.955), (-0.26, -0.22, 0.965), 0.088, STUCCO_T, (218, 236, 244), sides=12)
    # Lid resting flat beside the ice bucket
    dm.rod((-0.09, -0.21, 0.778), (-0.09, -0.21, 0.798), 0.098, STEEL, (182, 188, 194), sides=12)
    dm.rod((-0.09, -0.21, 0.798), (-0.09, -0.21, 0.818), 0.020, STEEL, (82, 84, 88), sides=8)
    # Ice tongs sticking up out of bucket
    dm.rod((-0.26, -0.22, 0.90), (-0.21, -0.18, 1.03), 0.008, STEEL, (218, 222, 226), sides=5)
    # Folded desert road map
    dm.box((0.20, -0.34, 0.76), (0.58, -0.10, 0.772), RMAP_T, (255, 255, 255), fit=True)
    # Guest folder booklet
    dm.box((0.60, -0.38, 0.76), (0.74, -0.14, 0.785), STUCCO_T, TEAL_DARK)
    if extra_bottle:
        # Thermos flask for an early-leaving traveller
        dm.rod((0.12, -0.18, 0.76), (0.12, -0.18, 0.98), 0.045, STEEL, (166, 62, 48), sides=10)
        dm.rod((0.12, -0.18, 0.98), (0.12, -0.18, 1.03), 0.046, STEEL, (214, 218, 222), sides=10)

    dm.solid((-0.80, -0.48, 0), (0.80, 0, 0.76))
    s.occupies((-0.82, -0.50, 0), (0.82, 0, 0.96))
    dm.make()
    # Two small motel cups on the tray
    rad = math.radians(facing)
    fx, fy = math.cos(rad), math.sin(rad)
    rx, ry = fy, -fx
    for off_x in (-0.39, -0.04):
        cx = at[0] + rx * off_x + fx * 0.29
        cy = at[1] + ry * off_x + fy * 0.29
        sets.cup(p, (cx, cy, F + 0.778), facing, (238, 234, 222), mug=False, seed=seed + int(off_x * 10))


def build_vanity(at, facing, seed=0):
    """Motel washbasin vanity corner with turquoise ceramic splashback tile, mirror, soap, and folded towels."""
    s = sets.Set(p, 'vanity %d' % seed, at, facing, seed)
    vm = s.mesh
    # Ceramic splashback panel on wall
    vm.box((-0.44, -0.025, 0.78), (0.44, -0.005, 1.72), BATH_TILE_T, (255, 255, 255), tile=0.55)
    # Mirror in walnut frame
    vm.box((-0.34, -0.045, 1.06), (0.34, -0.02, 1.66), WOOD_T, (148, 112, 78))
    vm.box((-0.30, -0.052, 1.10), (0.30, -0.04, 1.62), STEEL, (198, 212, 216), light=1.18)
    # Vanity light bar above mirror
    vm.box((-0.26, -0.09, 1.68), (0.26, -0.01, 1.76), STEEL, (248, 238, 206), light=1.45)
    # Chrome towel rail & folded desert towel
    vm.rod((-0.34, -0.09, 0.72), (0.34, -0.09, 0.72), 0.012, STEEL, (206, 210, 214), sides=6)
    tcol = (232, 224, 202) if seed % 2 == 0 else (142, 184, 182)
    vm.box((0.28, -0.09, 0.50), (0.42, -0.03, 0.72), STUCCO_T, tcol)
    s.occupies((-0.44, -0.09, 1.05), (0.44, 0, 1.78))
    vm.make()
    # Game bathroom sink WITH taps (2523): back=True puts it flush on the wall, dead center under the mirror!
    sink_s = sets.Set(p, 'sink %d' % seed, at, facing, 2523 + seed)
    sink_thing = sink_s.game(2523, 0.0, 0.0, 0.0, back=True)
    sink_s.solid_game(sink_thing, 0.0, -sink_thing.size[1] / 2)
    sink_s.mesh.make()


def build_luggage_rack(at, facing, bag_col=(118, 68, 48), seed=0):
    """Folding chrome motel luggage rack holding a worn traveller's suitcase/duffel bag."""
    s = sets.Set(p, 'luggage %d' % seed, at, facing, seed)
    lm = s.mesh
    for lx in (-0.28, 0.28):
        lm.rod((lx, -0.34, 0.0), (lx, -0.08, 0.44), 0.014, STEEL, (186, 190, 194), sides=6)
        lm.rod((lx, -0.08, 0.0), (lx, -0.34, 0.44), 0.014, STEEL, (186, 190, 194), sides=6)
    for ly in (-0.32, -0.21, -0.10):
        lm.box((-0.30, ly - 0.02, 0.43), (0.30, ly + 0.02, 0.45), STUCCO_T, (64, 52, 42))
    # Worn hardshell/vinyl suitcase
    lm.box((-0.26, -0.35, 0.45), (0.26, -0.07, 0.69), STUCCO_T, bag_col)
    lm.box((-0.07, -0.24, 0.69), (0.07, -0.18, 0.72), STEEL, (54, 48, 44))
    for sx in (-0.18, 0.18):
        lm.box((sx - 0.015, -0.355, 0.45), (sx + 0.015, -0.065, 0.695), STUCCO_T, (58, 42, 32))
    lm.solid((-0.30, -0.36, 0), (0.30, -0.04, 0.70))
    s.occupies((-0.32, -0.38, 0), (0.32, -0.02, 0.74))
    lm.make()


def build_motel_table(cx, cy, seed=0):
    """Compact motel table (0.74 x 0.74 m, 0.74 m high) with two chairs facing each other along X."""
    s = sets.Set(p, 'table %d' % seed, (cx, cy, F), 270, seed)
    tm = s.mesh
    tm.box((-0.37, -0.37, 0.705), (0.37, 0.37, 0.745), WOOD_T, (214, 186, 154))
    tm.box((-0.32, -0.32, 0.65), (0.32, 0.32, 0.705), WOOD_T, (148, 112, 78))
    tm.rod((0, 0, 0.03), (0, 0, 0.65), 0.038, STEEL, (54, 52, 50), sides=8)
    tm.box((-0.24, -0.035, 0.0), (0.24, 0.035, 0.032), STEEL, (54, 52, 50))
    tm.box((-0.035, -0.24, 0.0), (0.035, 0.24, 0.032), STEEL, (54, 52, 50))
    # Small ashtray & desert map / coffee saucer
    tm.rod((-0.14, 0.14, 0.745), (-0.14, 0.14, 0.772), 0.055, STUCCO_T, (146, 182, 178), sides=10)
    tm.box((0.02, -0.26, 0.745), (0.28, -0.02, 0.755), RMAP_T, (255, 255, 255), fit=True)
    tm.solid((-0.37, -0.37, 0), (0.37, 0.37, 0.745))
    s.occupies((-0.38, -0.38, 0), (0.38, 0.38, 0.80))
    tm.make()
    sets.cup(p, (cx - 0.16, cy - 0.16, F + 0.745), 0, (240, 232, 214), mug=True, seed=seed)
    # Chairs (1720 front is -y): placed along x at +-0.68 m facing each other across the table!
    prop(1720, cx - 0.68, cy, 0)
    prop(1720, cx + 0.68, cy, 180)


def hang(x, y, z, facing, texture, width, height, name):
    s = sets.Set(p, 'sign_' + name, (x, y, F), facing, 1)
    q = [(-width / 2, -0.018, z - F - height / 2), (width / 2, -0.018, z - F - height / 2),
         (width / 2, -0.018, z - F + height / 2), (-width / 2, -0.018, z - F + height / 2)]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.05)
    s.mesh.make()


# ---------------------------------------------------------------------------------------------------- ROOM 101 (Bay 1: x=-6.90..-1.48)
# Bed & coyote painting against solid NORTH wall (x = R1_X0)
build_motel_bed((R1_X0, -0.35, F), 0, CACTUS1_T, COYOTE1_T, seed=1)
# Buzzing CRT television on steel chains mounted on EAST dividing wall (x = R1_X1)
build_chained_tv((R1_X1, -0.35, F), 180, yaw_deg=0, seed=1)
# Humming air conditioner directly below the front double window (y = YF)
build_ac_unit((-4.54, YF, F), 90, seed=1)
# Low walnut dresser with ice bucket cleanly below the back twin windows (y = YB)
build_dresser_with_ice((-4.34, YB, F), 270, seed=1)
# Vanity sink & mirror on the east wall back corner (clear of back windows and door!)
build_vanity((R1_X1 - 0.02, 1.38, F), 180, seed=1)
# Luggage rack & worn suitcase on north-east wall
build_luggage_rack((R1_X0, 1.56, F), 0, bag_col=(118, 68, 48), seed=1)
# Window-side motel table + 2 chairs facing each other (clear of bed, nightstands, and door swing!)
build_motel_table(-3.75, -1.80, seed=1)
# Room checkout notice beside door
hang(R1_X1 - 0.004, -1.65, 1.56, 180, NOTICE_T, 0.36, 0.36, 'n101')

# ---------------------------------------------------------------------------------------------------- ROOM 102 (Bay 2: x=-1.26..+4.16)
# Mirrored! Bed & second coyote painting against solid SOUTH wall (x = R2_X1)
build_motel_bed((R2_X1, -0.35, F), 180, CACTUS2_T, COYOTE2_T, seed=2)
# Buzzing CRT television on steel chains mounted on WEST dividing wall (x = R2_X0)
build_chained_tv((R2_X0, -0.35, F), 0, yaw_deg=0, seed=2)
# Humming air conditioner below front double window (y = YF)
build_ac_unit((1.80, YF, F), 90, seed=2)
# Low walnut dresser with ice bucket & thermos below back twin windows (y = YB)
build_dresser_with_ice((1.24, YB, F), 270, seed=2, extra_bottle=True)
# Vanity sink & mirror on west wall back corner (clear of windows and door!)
build_vanity((R2_X0 + 0.02, 1.38, F), 0, seed=2)
# Luggage rack & suitcase on south-east back corner
build_luggage_rack((R2_X1, 1.56, F), 180, bag_col=(68, 86, 102), seed=2)
# Window-side table + 2 chairs facing each other (clear of bed, nightstands, and door swing!)
build_motel_table(1.00, -1.80, seed=2)
# Room checkout notice beside door
hang(R2_X0 + 0.004, -1.65, 1.56, 0, NOTICE_T, 0.36, 0.36, 'n102')

# ---------------------------------------------------------------------------------------------------- TINY MOTEL OFFICE (x=6.74..9.84)
# Check-in counter running E-W (x = 6.74..8.72, y = -0.38, depth 0.56 m):
# Clerk stands/sits behind on courtyard side (-y); wide 1.12 m walk-around aisle at x = 8.72..9.84 + open customer side (+y)!
os_ctr = sets.Set(p, 'office counter', (7.73, -0.38, F), 90, 30)
om = os_ctr.mesh
om.box((-0.99, -0.28, 0.0), (0.99, 0.28, 0.88), WOOD_T, (192, 158, 126))
om.box((-0.99, -0.29, 0.0), (0.99, -0.27, 0.10), STUCCO_T, TEAL_DARK)
for px in (-0.64, 0.0, 0.64):
    om.box((px - 0.26, -0.295, 0.16), (px + 0.26, -0.275, 0.80), WOOD_T, (158, 122, 86))
om.box((-1.02, -0.31, 0.88), (1.02, 0.31, 0.93), STUCCO_T, (216, 206, 184))
# Low rounded brass service bell
om.rod((0.68, -0.14, 0.93), (0.68, -0.14, 0.942), 0.052, STEEL, (64, 58, 52), sides=12)
om.rod((0.68, -0.14, 0.942), (0.68, -0.14, 0.968), 0.046, STEEL, (216, 178, 84), sides=12)
om.rod((0.68, -0.14, 0.968), (0.68, -0.14, 0.982), 0.030, STEEL, (226, 190, 96), sides=10)
om.rod((0.68, -0.14, 0.982), (0.68, -0.14, 0.996), 0.012, STEEL, (234, 204, 112), sides=8)
# Open guest register book
om.box((-0.10, -0.18, 0.93), (0.28, 0.10, 0.955), STUCCO_T, (238, 232, 214))
om.box((-0.10, -0.18, 0.93), (0.28, -0.17, 0.96), STUCCO_T, TEAL_DARK)
# Coffee carafe for tired travellers leaving early (stepped base + glass pot + dark coffee + handle)
om.rod((-0.78, -0.06, 0.93), (-0.78, -0.06, 0.955), 0.088, STEEL, (46, 46, 48), sides=12)
om.rod((-0.78, -0.06, 0.955), (-0.78, -0.06, 1.055), 0.072, STEEL, (72, 46, 32), sides=12)
om.rod((-0.78, -0.06, 1.055), (-0.78, -0.06, 1.115), 0.056, STEEL, (198, 210, 216), sides=12)
om.rod((-0.78, -0.06, 1.115), (-0.78, -0.06, 1.135), 0.050, STEEL, (48, 48, 50), sides=10)
om.box((-0.87, -0.075, 0.99), (-0.84, -0.045, 1.10), STEEL, (44, 44, 46))
os_ctr.mesh.solid((-1.02, -0.31, 0), (1.02, 0.31, 0.93))
os_ctr.occupies((-1.02, -0.31, 0), (1.02, 0.31, 1.02))
os_ctr.mesh.make()

# Compact vintage till (2753 keys at +y -> facing 90 puts keys toward -y clerk side; Set.game rests bottom on z!)
prop(2753, 7.45, -0.34, 90, z=F + 0.93, collide=False)
# Desk telephone & cups on counter
sets.telephone(p, (8.25, -0.38, F + 0.93), 270, (78, 72, 66), seed=31)
sets.cup(p, (6.92, -0.18, F + 0.93), 90, (240, 236, 222), seed=32)
sets.cup(p, (7.03, -0.14, F + 0.93), 90, (240, 236, 222), seed=33)

# Clerk swivel chair (1715 front is -y -> facing 90 puts front toward +y counter; keep clear of walk path!)
_cs = sets.Set(p, 'clerk chair', (7.92, -1.96, F), 90, 1715)
_ct = _cs.game(1715, 0, 0, 0)
_cw, _cd, _ch = _ct.size
_cs.mesh.solid((-_cw / 2, -_cd / 2, 0), (_cw / 2, _cd / 2, _ch))
_cs.occupies((-_cw / 2, -_cd / 2, 0), (_cw / 2, _cd / 2, _ch))
_cs.mesh.make()

# Humming office air conditioner below courtyard window (y = YF)
build_ac_unit((7.60, YF, F), 90, seed=3)

# Spare ice chest / bucket station beneath the back window (y = YB)
ice_st = sets.Set(p, 'office ice', (7.38, YB, F), 270, 34)
im = ice_st.mesh
im.box((-0.62, -0.44, 0.0), (0.62, -0.02, 0.72), STEEL, (198, 202, 206))
im.box((-0.64, -0.46, 0.72), (0.64, -0.01, 0.76), STEEL, (216, 220, 224))
for bx in (-0.36, 0.0, 0.36):
    im.rod((bx, -0.24, 0.76), (bx, -0.24, 0.92), 0.092, STEEL, (186, 192, 198), sides=12)
    im.rod((bx, -0.24, 0.91), (bx, -0.24, 0.932), 0.098, STEEL, (78, 84, 90), sides=12)
im.solid((-0.64, -0.46, 0), (0.64, 0, 0.76))
ice_st.occupies((-0.66, -0.48, 0), (0.66, 0, 0.96))
im.make()

# Small waiting chair tucked in the south-east corner (leaves full 1.12 m aisle around counter to clerk!)
prop(1720, OF_X1 - 0.40, -2.28, 180)
# Filing cabinet behind clerk in south-west corner
fc = sets.Set(p, 'filing cabinet', (OF_X0, -1.92, F), 0, 35)
fm = fc.mesh
fm.box((-0.26, -0.52, 0.0), (0.26, -0.02, 1.24), STEEL, (108, 122, 118))
for z0 in (0.06, 0.44, 0.82):
    fm.box((-0.23, -0.535, z0), (0.23, -0.515, z0 + 0.32), STEEL, (124, 138, 134))
    fm.box((-0.07, -0.55, z0 + 0.18), (0.07, -0.53, z0 + 0.21), STEEL, (198, 200, 204))
fm.solid((-0.26, -0.53, 0), (0.26, 0, 1.24))
fc.occupies((-0.28, -0.55, 0), (0.28, 0, 1.28))
fm.make()

# Potted desert plant beside back ice station (well clear of both ice station and glass office door!)
prop(2253, 8.42, YB - 0.36, 180)

# Glowing red "VACANCY" window sign hung squarely inside the LEFT pane of OF_WIN_E (solid box -> zero one-sided backs!)
vac_s = sets.Set(p, 'vacancy sign', (OF_X1 - 0.09, -1.23, F), 180, 36)
vac_s.mesh.box((-0.43, -0.015, 1.55 - F), (0.43, 0.015, 1.78 - F), STEEL, (38, 44, 48))
vac_s.mesh.face([(-0.42, 0.018, 1.56 - F), (0.42, 0.018, 1.56 - F), (0.42, 0.018, 1.77 - F), (-0.42, 0.018, 1.77 - F)],
                (0, 1, 0), VAC_T, uv=[(1, 1), (0, 1), (0, 0), (1, 0)], light=1.7)
vac_s.mesh.face([(-0.42, -0.018, 1.56 - F), (0.42, -0.018, 1.56 - F), (0.42, -0.018, 1.77 - F), (-0.42, -0.018, 1.77 - F)],
                (0, -1, 0), VAC_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.35)
vac_s.mesh.make()

# Office wall art: wooden key rack, rates sign, 1992 calendar, Fort Carson map (clear of window & door!)
hang(OF_X0 + 0.005, -0.42, 1.62, 0, KEYS_T, 0.62, 0.46, 'keys')
hang(OF_X0 + 0.005, 0.56, 1.62, 0, RATES_T, 0.46, 0.46, 'rates')
hang(OF_X0 + 0.005, 1.38, 1.62, 0, CAL_T, 0.46, 0.46, 'cal')
sets.picture(p, (OF_X1, 0.62, F), 180, image=pictures.state_map((-600, 800), (500, 1600), (512, 384)),
             width=0.34, height=0.26, z=1.52, mount=0.02, frame=WALNUT)

# Doormats right inside all 3 doors
mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 40)
mats.mesh.face([(DOOR_101_C - 0.46, YF + 0.04, F + 0.005), (DOOR_101_C + 0.46, YF + 0.04, F + 0.005),
                (DOOR_101_C + 0.46, YF + 0.64, F + 0.005), (DOOR_101_C - 0.46, YF + 0.64, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(DOOR_102_C - 0.46, YF + 0.04, F + 0.005), (DOOR_102_C + 0.46, YF + 0.04, F + 0.005),
                (DOOR_102_C + 0.46, YF + 0.64, F + 0.005), (DOOR_102_C - 0.46, YF + 0.64, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(OF_X1 - 0.64, DOOR_OF_C - 0.46, F + 0.005), (OF_X1 - 0.04, DOOR_OF_C - 0.46, F + 0.005),
                (OF_X1 - 0.04, DOOR_OF_C + 0.46, F + 0.005), (OF_X1 - 0.64, DOOR_OF_C + 0.46, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# Ceiling lamps (warm frosted flush domes fitting a low 2.42 m motel ceiling)
sets.ceiling_lamps(p, ((R1_X0 + R1_X1) / 2, (YF + YB) / 2, F), 270, H - F, rows=1, columns=1, style='dome', colour=(255, 238, 200))
sets.ceiling_lamps(p, ((R2_X0 + R2_X1) / 2, (YF + YB) / 2, F), 270, H - F, rows=1, columns=1, style='dome', colour=(255, 238, 200))
sets.ceiling_lamps(p, ((OF_X0 + OF_X1) / 2, (YF + YB) / 2, F), 270, H - F, rows=1, columns=1, style='dome', colour=(255, 240, 208))

# ---------------------------------------------------------------------------------------------------- people (3 locals + arriving travellers)
CLERK = (7.92, -1.16)
PAY = (8.10, 0.58)
NODES = [
    (11.35, DOOR_OF_C),     # 1: street just outside office door
    (9.05, DOOR_OF_C),      # 2: inside office door
    (8.10, 0.58),           # 3: at check-in counter (Pay)
    (7.60, 1.05),           # 4: beside ice station / key view
    (9.10, 0.15),           # 5: near street window / vacancy sign
]
LINKS = '1-2,2-3,3-4,2-5'
# Exits tucked behind the south-east concrete overhang pillar, completely out of sight from inside the office!
EXITS = [(13.5, -5.8), (15.0, -5.8)]
SPOTS = [(3, 270), (4, 90), (5, 0)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(R1_X0, YF, -0.3), *local(OF_X1, YB, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.MotelCarson]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.MotelCarson]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=22,50
Clerk=197, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=3, %.0f
''' % (box, ANGLE % 360, node(8.2, 0.2), *local(*CLERK, F + 1.0), turn(90), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(270))

# Two tired travellers staying in Rooms 101 and 102
CROWD = [
    (158, (-3.75 - 0.68 + 0.50, -1.80), life.heading(p, (1, 0)), 'PED, SEAT_idle'),  # Room 101: tired traveller seated facing +x
    (206, (2.25, 0.80), life.heading(p, (0, 1)), 'COP_AMBIENT, Copbrowse_loop'),      # Room 102: guest checking dresser/ice bucket
]
p.ini += '\n[Crowd.MotelCarson]\nRadius=45\nCenter=%s\n' % node(0.5, 0.0) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), heading, i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(13.5, DOOR_OF_C, 0.4)
p.opening((DOOR_101[0], Y_OUT_F, F), (DOOR_101[1], YF, DOOR_101[2]), axis=1)
p.opening((DOOR_102[0], Y_OUT_F, F), (DOOR_102[1], YF, DOOR_102[2]), axis=1)
p.opening((OF_X1, DOOR_OF[0], F), (X_OUT_E, DOOR_OF[1], DOOR_OF[2]), axis=0)
p.opening((R1_WIN_F[0], Y_OUT_F, SILL_F), (R1_WIN_F[1], YF, HEAD_F), axis=1)
p.opening((R2_WIN_F[0], Y_OUT_F, SILL_F), (R2_WIN_F[1], YF, HEAD_F), axis=1)
p.opening((OF_X1, OF_WIN_E[0], SILL_F), (X_OUT_E, OF_WIN_E[1], HEAD_F), axis=0)
p.opening((OF_WIN_F[0], Y_OUT_F, SILL_B), (OF_WIN_F[1], YF, HEAD_B), axis=1)
p.opening((OF_WIN_B[0], YB, SILL_B), (OF_WIN_B[1], Y_OUT_B, HEAD_B), axis=1)
for a, b in (*R1_WIN_B, *R2_WIN_B):
    p.opening((a, YB, SILL_B), (b, Y_OUT_B, HEAD_B), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'room 101 door': (DOOR_101_C, YF + 0.70),
    'room 101 bed': (-4.20, -0.35),
    'room 101 dresser': (-4.34, 1.05),
    'room 101 vanity': (-2.25, 1.30),
    'room 102 door': (DOOR_102_C, YF + 0.70),
    'room 102 bed': (1.45, -0.35),
    'room 102 dresser': (1.24, 1.05),
    'room 102 vanity': (-0.45, 1.30),
    'office door': (9.05, DOOR_OF_C),
    'office counter': PAY,
    'office clerk': CLERK,
    'office ice': (7.38, 1.10),
}.items()}

EYES = [local(*q) for q in (
    # Room 101
    (DOOR_101_C, YF + 0.85, 1.60), (-3.8, -0.35, 1.60), (-3.2, 0.95, 1.60), (-5.8, 0.85, 1.60),
    # Room 102
    (DOOR_102_C, YF + 0.85, 1.60), (1.0, -0.35, 1.60), (0.6, 0.95, 1.60), (3.0, 0.85, 1.60),
    # Office
    (9.05, DOOR_OF_C, 1.60), (8.10, 0.65, 1.60), (7.60, 1.05, 1.60), (7.73, -1.10, 1.60),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((17.5, -0.6, 1.85), (9.9, -0.3, 1.35), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((1.4, -0.4, 21.5), (1.4, -0.38, 0.0), (1280, 800), 54, cut=B.position[2] + 2.38)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-2.15, -2.05, 1.58), (-6.35, 0.15, 1.15), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((9.30, 1.48, 1.56), (7.10, -0.95, 1.08), (1280, 800), 84)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    room102 = look((-0.65, -2.00, 1.58), (3.55, 0.15, 1.15), (1280, 800), 82)
    room102.save(os.path.join(folder, 'room102.png'))
    tv101 = look((-5.30, -1.35, 1.48), (-1.48, -0.35, 1.65), (1280, 800), 76)
    tv101.save(os.path.join(folder, 'tv101.png'))
    courtyard = look((-1.37, -11.5, 1.8), (-1.37, -2.9, 1.4), (1280, 800), 72)
    courtyard.save(os.path.join(folder, 'courtyard.png'))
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
