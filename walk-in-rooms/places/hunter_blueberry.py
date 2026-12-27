"""Hunter's and angler's bungalow in Blueberry: swburbhaus01 (wooden siding house with front porch, double garage, backyard patio).

A lived-in 1992 Red County cabin-style home for an older hunter, his partner, and a visiting fishing buddy:
rough log-plank walls, dark walnut board ceiling with exposed timber beams, worn wide-plank wood floor,
river-stone fireplace with a mounted stag's head, sculpted freshwater trophy fish on walnut plaques
(plus one tiny state-record minnow), tall glass-front gun cabinet and ammo cupboard, oval braided wool rug
and sculpted hide rug, forged-iron antler chandelier, fly-tying bench under the front window, chest waders
and muddy boots by the door, big white chest freezer, compact camp kitchenette, and plaid lodge seating.

The main house body north of y = 3.20 holds the attached double garage, so the interior ends at y = 3.20.
Because swburbhaus01 appears 12 times on the map, we swap only this instance to a dedicated copy with [Map] Swap=.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import life
import pictures
import scene
import sets
import txd
from place import Place

p = Place('HunterBlueberry', 'swburbhaus01', (258, -119), 101900, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of swburbhaus01 (turned 180 deg around z: local +x is west toward the street, local -x is east toward backyard,
# local +y is south toward the double garage, local -y is north toward the fireplace end wall):
F, H = 0.56, 2.94                  # floor 5.2 cm above porch/patio tilered (0.508); dark beamed ceiling under 3.008 eaves
X0, X1 = -2.82, 2.82               # inner faces of back and front walls: 5.64 m wide
Y0, Y1 = -9.16, 3.20               # inner faces of fireplace wall and garage partition wall: 12.36 m long

# Exact door bounds: openings are 0.89 x 2.07 so the 0.95 x 2.10 swinging leaves overlap by 3.0 cm on left, right, and top!
DOOR_F_RAW = (0.773, 1.781, 0.703, 2.672)       # front door comptdoor1 at x = 2.906
DOOR_F_C = 1.277
DOOR_F = (DOOR_F_C - 0.445, DOOR_F_C + 0.445, F + 2.07)

DOOR_B_RAW = (0.367, 2.188, 0.508, 2.594)       # back patio sw_patiodoors at x = -2.898
DOOR_B_LEAF = (0.397, 1.287, F + 2.07)          # 0.89 x 2.07 opening behind the 0.95 x 2.10 'shop_narrow' leaf
DOOR_B_FIXED = (1.317, 2.188)                   # fixed clear glass north patio panel

# 7 real windows in the south half (y = -9.16..3.20):
FRONT_W1 = (-8.086, -6.359, 1.273, 2.688)       # fly-tying double window
FRONT_W2 = (-4.344, -1.602, 1.258, 2.688)       # living/map-table picture window
BACK_W1 = (-8.078, -7.250, 1.422, 2.594)        # den back window
BACK_W_HIGH = (-5.219, -4.438, 2.008, 2.594)    # high window over ammo cupboard
BACK_W2 = (-2.320, -1.492, 1.422, 2.594)        # back window beside kitchenette
SOUTH_W1 = (-1.953, -1.039, 1.523, 2.688)       # left of fireplace
SOUTH_W2 = (1.047, 1.961, 1.523, 2.688)         # right of fireplace

FRONT_GLASS, BACK_GLASS, SOUTH_GLASS = 2.95, -2.95, -9.29


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# ---------------------------------------------------------------------------------------------------- rich crafted textures
# NOTE: scene.picture renders the texture directly without multiplying by vertex day/night colors,
# so solid wood/metal/cloth materials get their own real tinted textures with subtle natural grain!
rng = np.random.RandomState(42)


def solid_tex(name, rgb, noise=4.0, streak=None):
    arr = np.full((64, 64, 3), np.asarray(rgb, float), dtype=float)
    r = np.random.RandomState(sum(ord(c) for c in name) + 17)
    if streak == 'h':
        arr += r.normal(0, noise * 1.4, (64, 1, 1))
    elif streak == 'v':
        arr += r.normal(0, noise * 1.4, (1, 64, 1))
    arr += r.normal(0, noise, (64, 64, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


CREAM = (232, 224, 200)
INK = (34, 28, 22)
BRASS = (192, 154, 72)
FOREST = (42, 68, 46)
BURGUNDY = (122, 42, 36)
WALNUT = (72, 48, 32)

WALNUT_T = solid_tex('hb_walnut', (74, 48, 30), noise=3.5, streak='h')
OAK_T = solid_tex('hb_oak', (116, 80, 48), noise=4.0, streak='h')
PINE_T = solid_tex('hb_pine', (168, 126, 82), noise=4.0, streak='h')
IRON_T = solid_tex('hb_iron', (44, 46, 48), noise=2.5)
STEEL_T = solid_tex('hb_steel', (178, 182, 184), noise=3.0)
BRASS_T = solid_tex('hb_brass', (196, 156, 70), noise=2.5)
FOREST_T = solid_tex('hb_forest', (44, 72, 48), noise=3.0)
BAIZE_T = solid_tex('hb_baize', (34, 58, 40), noise=2.5)
OLIVE_T = solid_tex('hb_olive', (66, 84, 54), noise=3.5)
BOOT_BRN_T = solid_tex('hb_bootb', (92, 54, 30), noise=4.0)
BOOT_GRN_T = solid_tex('hb_bootg', (46, 68, 44), noise=3.0)
BOOT_TAN_T = solid_tex('hb_boott', (134, 92, 52), noise=3.5)
BURG_T = solid_tex('hb_burg', (148, 46, 38), noise=3.0)
CREAM_T = solid_tex('hb_cream', (226, 218, 198), noise=3.0)
WHITE_T = solid_tex('hb_white', (226, 224, 214), noise=2.5)
SOOT_T = solid_tex('hb_soot', (32, 26, 24), noise=3.5)
SLATE_T = solid_tex('hb_slate', (74, 70, 64), noise=3.5)
SHADE_T = solid_tex('hb_shade', (248, 228, 174), noise=2.5)
ANTLER_T = solid_tex('hb_antler', (208, 192, 160), noise=4.0)
EMBER_T = solid_tex('hb_ember', (242, 118, 32), noise=8.0)

# 1. Rough horizontal split-log cabin wall boards (SCALAR brightness offset -> zero rainbow planks!)
log_arr = np.zeros((256, 256, 3), dtype=float)
n_logs = 8
lh = 256 // n_logs
for i in range(n_logs):
    y0, y1 = i * lh, (i + 1) * lh
    base = np.array([128.0, 88.0, 54.0]) + rng.uniform(-16, 16)
    for r in range(lh):
        t = r / float(lh - 1)
        shade = 0.78 + 0.30 * math.sin(t * math.pi)
        if r < 2 or r >= lh - 2:
            log_arr[y0 + r, :] = (50, 36, 26)  # dark mortar/chink groove
        else:
            log_arr[y0 + r, :] = base * shade
    for _ in range(18):
        gy = y0 + rng.randint(3, lh - 3)
        log_arr[gy:gy + 1, :] += rng.uniform(-14, 10)
    if rng.rand() < 0.7:
        kx, ky = rng.randint(16, 240), y0 + rng.randint(7, lh - 7)
        for dy in range(-3, 4):
            for dx in range(-6, 7):
                if (dx / 6.0) ** 2 + (dy / 3.0) ** 2 < 1.0:
                    log_arr[ky + dy, (kx + dx) % 256] *= 0.66
log_arr += rng.normal(0, 4.0, (256, 256, 1))
LOG_T = p.texture('hb_logs', Image.fromarray(np.clip(log_arr, 0, 255).astype(np.uint8)), plain=True)

# 2. Worn wide-plank hardwood floor (SCALAR variation -> rich authentic warm oak planks!)
fl_arr = np.zeros((256, 256, 3), dtype=float)
n_planks = 6
pw = 256 // n_planks
for i in range(n_planks):
    x0 = i * pw
    x1 = 256 if i == n_planks - 1 else (i + 1) * pw
    base = np.array([142.0, 98.0, 62.0]) + rng.uniform(-18, 18)
    fl_arr[:, x0:x1] = base
    jy = rng.randint(24, 232)
    fl_arr[jy:jy + 2, x0:x1] = (52, 36, 22)
    fl_arr[:, x0:x0 + 2] = (52, 36, 22)
    for _ in range(18):
        gx = x0 + rng.randint(2, max(3, x1 - x0 - 2))
        fl_arr[:, gx:gx + 1] += rng.uniform(-12, 10)
fl_arr += rng.normal(0, 4.0, (256, 256, 1))
FLOOR_T = p.texture('hb_floor', Image.fromarray(np.clip(fl_arr, 0, 255).astype(np.uint8)), plain=True)

# 3. Aged dark-walnut ceiling boards (SCALAR variation)
cl_arr = np.zeros((128, 128, 3), dtype=float)
for i in range(8):
    y0, y1 = i * 16, (i + 1) * 16
    base = np.array([92.0, 64.0, 42.0]) + rng.uniform(-11, 11)
    cl_arr[y0:y1, :] = base
    cl_arr[y0:y0 + 1, :] = (40, 28, 18)
cl_arr += rng.normal(0, 3.0, (128, 128, 1))
CEIL_T = p.texture('hb_ceil', Image.fromarray(np.clip(cl_arr, 0, 255).astype(np.uint8)), plain=True)

# 4. Natural grey/tan/slate river-stone masonry for the fireplace
st_img = Image.new('RGB', (256, 256), (92, 86, 78))
ds = ImageDraw.Draw(st_img)
st_rng = np.random.RandomState(43)
rows_y = [0, 38, 72, 114, 148, 188, 224, 256]
palette = [(134, 126, 114), (114, 108, 100), (146, 128, 108), (98, 94, 88), (156, 142, 122), (122, 106, 92)]
for r in range(len(rows_y) - 1):
    y0, y1 = rows_y[r], rows_y[r + 1]
    x = -st_rng.randint(0, 22)
    while x < 256:
        w = st_rng.randint(36, 72)
        h_pad = st_rng.randint(2, 5)
        c0 = palette[st_rng.randint(0, len(palette))]
        delta = st_rng.randint(-12, 12)
        c = tuple(int(np.clip(ch + delta, 40, 220)) for ch in c0)
        ds.rounded_rectangle((x + 3, y0 + h_pad, x + w - 3, y1 - h_pad), radius=min(10, (y1 - y0) // 3), fill=c)
        hi = tuple(min(240, ch + 16) for ch in c)
        ds.arc((x + 5, y0 + h_pad + 2, x + w - 5, y1 - h_pad - 2), 190, 340, fill=hi, width=2)
        x += w
st_arr = np.asarray(st_img, float) + st_rng.normal(0, 5.5, (256, 256, 1))
STONE_T = p.texture('hb_stone', Image.fromarray(np.clip(st_arr, 0, 255).astype(np.uint8)), plain=True)

# 5. Oval braided wool rug texture (plain=True: concentric braided rings are symmetric, never mirrored)
braid = Image.new('RGB', (512, 512), (128, 90, 56))
dbr = ImageDraw.Draw(braid)
for rad, col in (
    (254, (44, 68, 48)), (234, (132, 52, 42)), (216, (218, 198, 162)), (200, (92, 62, 42)),
    (176, (56, 86, 62)), (150, (186, 140, 68)), (130, (134, 52, 42)), (106, (224, 208, 174)),
    (82, (48, 72, 52)), (56, (162, 118, 66)), (32, (118, 46, 38)),
):
    dbr.ellipse((256 - rad, 256 - rad, 256 + rad, 256 + rad), fill=col, outline=(36, 28, 22), width=2)
br_arr = np.asarray(braid, float)
yy, xx = np.mgrid[0:512, 0:512]
rr = np.hypot(xx - 256, yy - 256)
ang = np.arctan2(yy - 256, xx - 256)
stitch = 9.0 * np.sin(rr * 1.45) * np.cos(ang * 48)
br_arr = np.clip(br_arr + stitch[..., None] + rng.normal(0, 3, (512, 512, 1)), 0, 255)
BRAID_T = p.texture('hb_braid', Image.fromarray(br_arr.astype(np.uint8)), plain=True)

# 6. Hide rug fur texture (plain=True: symmetric organic fur hide)
hd_arr = np.zeros((256, 256, 3), dtype=float)
yy, xx = np.mgrid[0:256, 0:256]
dist = np.hypot((xx - 128) / 118.0, (yy - 128) / 118.0)
t_grad = np.clip(dist, 0, 1)
c_in, c_out = np.array([156, 112, 74]), np.array([62, 40, 24])
hd_arr = c_in * (1 - t_grad[..., None] ** 1.4) + c_out * (t_grad[..., None] ** 1.4)
hd_arr *= (1.0 - np.exp(-((xx - 128) / 18.0) ** 2)[..., None] * 0.28)
fur_rng = np.random.RandomState(45)
for _ in range(900):
    fx, fy, fl = fur_rng.randint(0, 255), fur_rng.randint(0, 248), fur_rng.randint(4, 11)
    hd_arr[fy:fy + fl, fx:fx + 1] += fur_rng.uniform(-12, 14)
HIDE_T = p.texture('hb_hide', Image.fromarray(np.clip(hd_arr, 0, 255).astype(np.uint8)), plain=True)

# 7. Painted freshwater fish flank textures
def make_fish_tex(name, top_c, mid_c, belly_c, stripe_c=None, spots=False, bars=False):
    arr = np.zeros((128, 256, 3), dtype=float)
    for y in range(128):
        t = y / 127.0
        if t < 0.48:
            k = t / 0.48
            arr[y, :] = np.array(top_c) * (1 - k) + np.array(mid_c) * k
        else:
            k = (t - 0.48) / 0.52
            arr[y, :] = np.array(mid_c) * (1 - k) + np.array(belly_c) * k
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    if stripe_c:
        d.rectangle((0, 50, 255, 68), fill=stripe_c)
    fr = np.random.RandomState(len(name) * 7)
    if spots:
        for _ in range(140):
            sx, sy = fr.randint(4, 252), fr.randint(8, 86)
            d.ellipse((sx - 2, sy - 2, sx + 2, sy + 2), fill=(26, 30, 22))
    if bars:
        for bx in range(14, 250, 22):
            d.polygon([(bx, 10), (bx + 9, 10), (bx + 5, 76), (bx - 2, 76)], fill=(208, 198, 128))
    d.arc((184, 28, 212, 98), 100, 260, fill=(32, 34, 26), width=3)
    d.ellipse((212, 40, 232, 60), fill=(224, 194, 92), outline=(24, 20, 16), width=2)
    d.ellipse((218, 45, 227, 55), fill=(18, 16, 14))
    return p.texture(name, im)


BASS_T = make_fish_tex('hb_bass', (50, 78, 42), (108, 128, 76), (222, 218, 196), stripe_c=(44, 62, 32), spots=True)
TROUT_T = make_fish_tex('hb_trout', (48, 84, 66), (168, 186, 174), (228, 224, 214), stripe_c=(206, 104, 114), spots=True)
PIKE_T = make_fish_tex('hb_pike', (46, 74, 40), (96, 118, 64), (218, 212, 184), bars=True)
MINNOW_T = make_fish_tex('hb_minnow', (88, 96, 86), (176, 182, 174), (226, 226, 218), stripe_c=(72, 80, 74))


def sign(name, size, bg, lines, border=None, face='georgiab'):
    w, h = size
    im = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=border, width=max(2, h // 22))
    for y, text, tall, col in lines:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=col, anchor='mm')
    return p.texture(name, im)


sign('hb_plaq_b', (256, 64), (42, 30, 18), [(0.34, 'LARGEMOUTH BASS', .36, BRASS), (0.72, "9.2 LB - FISHER'S LAGOON 1989", .26, CREAM)], border=BRASS)
sign('hb_plaq_t', (256, 64), (42, 30, 18), [(0.34, 'RAINBOW TROUT', .36, BRASS), (0.72, '6.8 LB - FLINT RIVER 1991', .26, CREAM)], border=BRASS)
sign('hb_plaq_p', (256, 64), (42, 30, 18), [(0.34, 'NORTHERN PIKE', .36, BRASS), (0.72, '14.5 LB - SHADY CREEKS 1988', .26, CREAM)], border=BRASS)
sign('hb_plaq_m', (256, 64), (42, 30, 18), [(0.34, 'RECORD MINNOW', .34, BRASS), (0.72, '0.08 LB - BLUEBERRY 1990', .25, CREAM)], border=BRASS)
sign('hb_addr', (256, 128), WALNUT, [(0.5, '412', .66, BRASS)], border=BRASS, face='georgiab')

# 8. Vintage 1992 Blueberry Sportsmen's Club Calendar (October 1992 started Thursday)
cal = Image.new('RGB', (256, 256), (238, 232, 214))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 74), fill=FOREST)
dc.text((128, 28), 'BLUEBERRY ROD & GUN', font=font(19, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 55), 'OCTOBER 1992', font=font(18, 'arialbd'), fill=(230, 198, 120), anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=BURGUNDY if i == 0 else FOREST, anchor='mm')
dc.line((10, 105, 246, 105), fill=(170, 162, 148), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 4:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 17:
            dc.ellipse((x - 12, y - 9, x + 12, y + 9), outline=BURGUNDY, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=WALNUT, width=4)
CAL_T = p.texture('hb_cal', cal)

# 9. Trout Flies of Red County chart
fc = Image.new('RGB', (512, 256), (236, 228, 204))
dfc = ImageDraw.Draw(fc)
dfc.rectangle((8, 8, 503, 247), outline=WALNUT, width=6)
dfc.rectangle((16, 16, 495, 239), outline=FOREST, width=2)
dfc.text((256, 36), 'TROUT FLIES OF RED COUNTY', font=font(22, 'georgiab'), fill=FOREST, anchor='mm')
dfc.line((44, 54, 468, 54), fill=WALNUT, width=2)
fly_info = [
    ('Woolly Bugger', (68, 72, 46), (132, 86, 48)),
    ('Red Quill', (158, 54, 42), (218, 198, 168)),
    ('Royal Coachman', (148, 42, 44), (242, 236, 218)),
    ('Green Drake', (94, 134, 68), (222, 210, 152)),
    ('Elk Hair Caddis', (146, 108, 66), (206, 184, 146)),
    ('Copper John', (178, 114, 52), (48, 44, 40)),
]
for i, (fname, body_c, wing_c) in enumerate(fly_info):
    cx, cy = 100 + (i % 3) * 156, 100 + (i // 3) * 90
    dfc.line((cx - 34, cy, cx + 22, cy), fill=(52, 54, 58), width=3)
    dfc.arc((cx + 12, cy - 2, cx + 34, cy + 20), 270, 180, fill=(52, 54, 58), width=3)
    dfc.polygon([(cx - 18, cy - 2), (cx + 12, cy - 22), (cx + 18, cy - 4)], fill=wing_c)
    dfc.ellipse((cx - 22, cy - 8, cx + 18, cy + 8), fill=body_c, outline=INK, width=1)
    dfc.line((cx - 22, cy, cx - 44, cy - 7), fill=wing_c, width=2)
    dfc.line((cx - 22, cy, cx - 44, cy + 5), fill=body_c, width=2)
    dfc.text((cx, cy + 32), fname, font=font(14, 'arialbd'), fill=INK, anchor='mm')
FLYCHART_T = p.texture('hb_flychart', fc)

# 10. Crisp chest freezer masking-tape labels
fz = Image.new('RGB', (512, 128), (226, 224, 214))
dfz = ImageDraw.Draw(fz)
for x0, txt in ((18, 'ELK STEAKS'), (182, 'VENISON'), (346, 'TROUT')):
    dfz.rectangle((x0, 26, x0 + 148, 98), fill=(244, 228, 174), outline=(168, 152, 112), width=3)
    dfz.text((x0 + 74, 62), txt, font=font(21, 'arialbd'), fill=(42, 34, 24), anchor='mm')
FREEZER_T = p.texture('hb_freezer', fz)

# 11. Dark forest-green & burgundy flannel plaid
pl = Image.new('RGB', (128, 128), (44, 68, 48))
dpl = ImageDraw.Draw(pl)
for x in range(0, 128, 32):
    dpl.rectangle((x, 0, x + 10, 127), fill=(118, 42, 38))
    dpl.rectangle((0, x, 127, x + 10), fill=(118, 42, 38))
    dpl.rectangle((x + 18, 0, x + 21, 127), fill=(204, 178, 124))
    dpl.rectangle((0, x + 18, 127, x + 21), fill=(204, 178, 124))
pl_arr = np.asarray(pl, float) + rng.normal(0, 3.5, (128, 128, 1))
PLAID_T = p.texture('hb_plaid', Image.fromarray(np.clip(pl_arr, 0, 255).astype(np.uint8)), plain=True)

# 12. Ribbed dark coir doormat
mat = Image.new('RGB', (64, 64), (78, 58, 40))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(48, 34, 22))
MAT_T = p.texture('hb_mat', mat, plain=True)

# 13. Unrolled Red County topo/river map on table
TMAP_T = p.texture('hb_tblmap', pictures.state_map((-250, -750), (950, 250), (512, 512)))

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, tile=tile_sz, light=light)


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
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, LOG_T, tile=1.45)
            z = max(z, g1)
    for z0, z1, tex, thick in ((F, F + 0.11, WALNUT_T, 0.024), (H - 0.09, H, WALNUT_T, 0.026)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, tex)


def solid_wall(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.12 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 1.35)
flat(X1, DOOR_F_RAW[0], 3.04, DOOR_F_RAW[1], F, True, FLOOR_T, 1.35)
flat(-3.04, DOOR_B_RAW[0], X0, DOOR_B_RAW[1], F, True, FLOOR_T, 1.35)
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 1.25, light=1.08)

# Exposed heavy dark-walnut timber cross-beams & central ridge beam
for by in (-8.10, -6.10, -4.10, -2.10, -0.10, 1.90):
    m.box((X0, by - 0.08, H - 0.15), (X1, by + 0.08, H), WALNUT_T)
m.box((-0.09, Y0, H - 0.17), (0.09, Y1, H), WALNUT_T)

m.solid((X0 - 0.22, Y0 - 0.20, F - 0.12), (X1 + 0.22, Y1 + 0.20, F))

front_holes = [(DOOR_F[0], DOOR_F[1], F, DOOR_F[2])] + [FRONT_W1, FRONT_W2]
back_holes = [(DOOR_B_RAW[0], DOOR_B_RAW[1], F, DOOR_F[2])] + [BACK_W1, BACK_W_HIGH, BACK_W2]
south_holes = [SOUTH_W1, SOUTH_W2]

wall(0, X1, Y0, Y1, -1, front_holes)
wall(0, X0, Y0, Y1, 1, back_holes)
wall(1, Y0, X0, X1, 1, south_holes)
wall(1, Y1, X0, X1, -1)

solid_wall(0, X1, Y0, Y1, 1, front_holes)
solid_wall(0, X0, Y0, Y1, -1, back_holes)
solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(1, Y1, X0, X1, 1)
m.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 1)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 2)


def build_window(axis, a0, a1, z0, z1, pane_at, inner, into, valance=True):
    # Full wall-depth framing (deep=0.075) seals every exterior reveal edge so zero slit shows!
    def box(u0, u1, w0, w1, deep=0.075, at=pane_at, tex=WALNUT_T):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, tex)

    box(a0 - 0.01, a1 + 0.01, z0 - 0.015, z0 + 0.045)
    box(a0 - 0.01, a1 + 0.01, z1 - 0.045, z1 + 0.015)
    box(a0 - 0.01, a0 + 0.045, z0 - 0.015, z1 + 0.015)
    box(a1 - 0.045, a1 + 0.01, z0 - 0.015, z1 + 0.015)
    if a1 - a0 > 1.4:
        mid = (a0 + a1) / 2
        box(mid - 0.025, mid + 0.025, z0, z1, deep=0.035)
    if z1 - z0 > 0.9:
        hz = z0 + (z1 - z0) * 0.52
        box(a0, a1, hz - 0.02, hz + 0.02, deep=0.028)
    # Interior window casing
    box(a0 - 0.06, a1 + 0.06, z0 - 0.05, z0 + 0.005, deep=0.055, at=inner + 0.03 * into, tex=OAK_T)
    box(a0 - 0.06, a1 + 0.06, z1 - 0.005, z1 + 0.055, deep=0.03, at=inner + 0.025 * into, tex=WALNUT_T)
    # Clear glass pane
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (-into, 0, 0) if axis == 0 else (0, -into, 0)
    glass.mesh.face(q, normal, 'a51_glass', (215, 224, 230), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    if valance and z1 - z0 > 0.85:
        v_at = inner + 0.055 * into
        low, high = [0, 0, z1 - 0.22], [0, 0, z1 + 0.02]
        low[axis], high[axis] = sorted((v_at - 0.02, v_at + 0.02))
        low[1 - axis], high[1 - axis] = a0 - 0.05, a1 + 0.05
        frames.mesh.box(low, high, PLAID_T, fit=True)
        for edge_u in (a0 - 0.04, a1 - 0.13):
            low, high = [0, 0, z0 + 0.02], [0, 0, z1 - 0.20]
            low[axis], high[axis] = sorted((v_at - 0.018, v_at + 0.018))
            low[1 - axis], high[1 - axis] = edge_u, edge_u + 0.17
            frames.mesh.box(low, high, PLAID_T, fit=True)


for w in (FRONT_W1, FRONT_W2):
    build_window(0, *w, FRONT_GLASS, X1, -1, valance=True)
for w in (BACK_W1, BACK_W2):
    build_window(0, *w, BACK_GLASS, X0, 1, valance=True)
build_window(0, *BACK_W_HIGH, BACK_GLASS, X0, 1, valance=False)
for w in (SOUTH_W1, SOUTH_W2):
    build_window(1, *w, SOUTH_GLASS, Y0, 1, valance=True)

# Front door jamb trim filling gap between DOOR_F_RAW (0.773..1.781) and DOOR_F (0.832..1.722, top 2.63) -> airtight!
frames.mesh.box((X1 + 0.005, DOOR_F_RAW[0] - 0.01, 0.46), (3.02, DOOR_F[0], DOOR_F_RAW[3] + 0.02), WALNUT_T, solid=True)
frames.mesh.box((X1 + 0.005, DOOR_F[1], 0.46), (3.02, DOOR_F_RAW[1] + 0.01, DOOR_F_RAW[3] + 0.02), WALNUT_T, solid=True)
frames.mesh.box((X1 + 0.005, DOOR_F[0], DOOR_F[2]), (3.02, DOOR_F[1], DOOR_F_RAW[3] + 0.02), WALNUT_T, solid=True)
# Clean low cedar threshold spanning the lowered front sill (flush with porch at 0.508 and floor F at 0.56)
frames.mesh.box((X1 - 0.02, DOOR_F_RAW[0] - 0.015, 0.46), (3.22, DOOR_F_RAW[1] + 0.015, F + 0.004), OAK_T)
p.explain('slit: the wall is open near (253.',
          'no gap in the wall: the original concrete door sill step sw_stairs1 (z=0.703) was lowered to a flat oak threshold at F=0.56 for a smooth 5 cm step')

# Back patio door frame + fixed clear glass north half + 3 cm jamb overlaps on swinging south leaf!
# Keep clear separation from hb_haus cut.frame top (DOOR_F[2] + 0.025 = 2.655) so zero coplanar faces!
frames.mesh.box((-2.985, DOOR_B_RAW[0] - 0.005, 0.515), (-2.835, DOOR_B_LEAF[0], DOOR_F[2] + 0.015), WALNUT_T, solid=True)
frames.mesh.box((-2.985, DOOR_B_LEAF[1], 0.515), (-2.835, DOOR_B_FIXED[0] + 0.04, DOOR_F[2] + 0.015), WALNUT_T, solid=True)
frames.mesh.box((-2.985, DOOR_B_FIXED[1] - 0.04, 0.515), (-2.835, DOOR_B_RAW[1] + 0.005, DOOR_F[2] + 0.015), WALNUT_T, solid=True)
frames.mesh.box((-2.985, DOOR_B_RAW[0] - 0.005, DOOR_F[2]), (-2.835, DOOR_B_RAW[1] + 0.005, DOOR_F[2] + 0.02), WALNUT_T, solid=True)
frames.mesh.box((-2.985, DOOR_B_FIXED[0], 0.515), (-2.835, DOOR_B_FIXED[1], F + 0.06), WALNUT_T, solid=True)
glass.mesh.face([(-2.93, DOOR_B_FIXED[0] + 0.04, F + 0.06), (-2.93, DOOR_B_FIXED[1] - 0.04, F + 0.06),
                 (-2.93, DOOR_B_FIXED[1] - 0.04, DOOR_F[2]), (-2.93, DOOR_B_FIXED[0] + 0.04, DOOR_F[2])],
                (1, 0, 0), 'a51_glass', (215, 224, 230), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
glass.mesh.solid((-2.95, DOOR_B_FIXED[0] + 0.04, F + 0.06), (-2.91, DOOR_B_FIXED[1] - 0.04, DOOR_F[2]))

# Exterior house number plaque "412" facing +x (letter 'X'!) right above front door
frames.mesh.box((3.01, DOOR_F_C - 0.20, 2.70), (3.04, DOOR_F_C + 0.20, 2.87), WALNUT_T,
                faces={'X': dict(texture='hb_addr', colour=(255, 255, 255), fit=True)})

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging doors (0.95 x 2.10 leaves overlap the 0.89 x 2.07 openings by 3.0 cm on left, right, and top!)
front_door = p.door('dark', (2.93, DOOR_F_C - 0.475, F), 90)
back_door = p.door('shop_narrow', (-2.93, DOOR_B_LEAF[0] - 0.03, F), 90)

# ---------------------------------------------------------------------------------------------------- swap unique swburbhaus01 copy
# swburbhaus01 appears 12 times on the map, so we make a dedicated model copy and swap ONLY this instance via [Map] Swap=.
vis_holes = [
    ((X1 - 0.02, DOOR_F_RAW[0], F), (3.22, DOOR_F_RAW[1], DOOR_F_RAW[3] + 0.01)),
    ((-3.12, DOOR_B_RAW[0], 0.51), (X0 + 0.02, DOOR_B_RAW[1], DOOR_F[2] + 0.028)),
    ((X1 - 0.02, FRONT_W1[0], FRONT_W1[2]), (3.12, FRONT_W1[1], FRONT_W1[3])),
    ((X1 - 0.02, FRONT_W2[0], FRONT_W2[2]), (3.12, FRONT_W2[1], FRONT_W2[3])),
    ((-3.12, BACK_W1[0], BACK_W1[2]), (X0 + 0.02, BACK_W1[1], BACK_W1[3])),
    ((-3.12, BACK_W_HIGH[0], BACK_W_HIGH[2]), (X0 + 0.02, BACK_W_HIGH[1], BACK_W_HIGH[3])),
    ((-3.12, BACK_W2[0], BACK_W2[2]), (X0 + 0.02, BACK_W2[1], BACK_W2[3])),
    ((SOUTH_W1[0], -9.45, SOUTH_W1[2]), (SOUTH_W1[1], Y0 + 0.02, SOUTH_W1[3])),
    ((SOUTH_W2[0], -9.45, SOUTH_W2[2]), (SOUTH_W2[1], Y0 + 0.02, SOUTH_W2[3])),
]
ROOM = ((X0 - 0.02, Y0 - 0.02, 0.51), (X1 + 0.02, Y1 + 0.02, H + 0.05))
parts = []
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

WOOD_UV = 0.25
parts.append(cut.frame((X1, DOOR_F_RAW[0], F - 0.04), (3.00, DOOR_F_RAW[1], DOOR_F_RAW[3]), 0, 'des_ntwnwall1', uv=WOOD_UV))
parts.append(cut.frame((-3.00, DOOR_B_RAW[0], 0.51), (X0, DOOR_B_RAW[1], DOOR_F[2] + 0.025), 0, 'des_ntwnwall1', uv=WOOD_UV))
for w in (FRONT_W1, FRONT_W2):
    parts.append(cut.frame((X1, w[0], w[2]), (3.00, w[1], w[3]), 0, 'des_ntwnwall1', uv=WOOD_UV))
for w in (BACK_W1, BACK_W_HIGH, BACK_W2):
    parts.append(cut.frame((-3.00, w[0], w[2]), (X0, w[1], w[3]), 0, 'des_ntwnwall1', uv=WOOD_UV))
for w in (SOUTH_W1, SOUTH_W2):
    parts.append(cut.frame((w[0], -9.344, w[2]), (w[1], Y0, w[3]), 1, 'des_ntwnwall1', uv=WOOD_UV))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in vis_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))

new_bldg = p.model(scene.Thing('hb_haus', B.archive, B.position, B.rows, parts, solid, quaternion=B.quaternion), 'hb_haus')
new_bldg.copy_of, new_bldg.copy_name = B.number, B.name
new_bldg.flags = 0x200000  # original swburbhaus01 porch railing is double-sided in game; avoid false one-sided warning
new_bldg.outside = True
p.context[p.context.index(B)] = new_bldg
p.building = new_bldg
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (B.number, new_bldg.number, *B.position))
B = new_bldg

# Widen the narrow 0.33 m gap in the front yard iron fence to a 1.33 m walkable gate (world +y = local -y)
p.move('dyn_f_iron_1', (242.83, -117.12), (0.0, 1.0, 0.0))

# ---------------------------------------------------------------------------------------------------- helper
def prop(number, x, y, facing, z=F, collide=True, spin=0):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def prop_on_wall(number, x, y, facing, z):
    s = sets.Set(p, 'wall %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    return s.game(number, 0, 0, 0)


# ---------------------------------------------------------------------------------------------------- 1. stone fireplace + stag's head
fp = sets.Set(p, 'stone fireplace', (0.0, Y0, F), 90, 10)
fm = fp.mesh
fm.box((-1.02, -1.04, 0.0), (1.02, -0.01, 0.16), STONE_T)
fm.box((-0.94, -0.84, 0.16), (-0.54, -0.01, 1.38), STONE_T)
fm.box((0.54, -0.84, 0.16), (0.94, -0.01, 1.38), STONE_T)
fm.box((-0.54, -0.20, 0.16), (0.54, -0.01, 1.38), SOOT_T)
fm.box((-0.94, -0.84, 0.96), (0.94, -0.01, 1.38), STONE_T)
fm.box((-0.56, -0.85, 0.92), (0.56, -0.80, 0.98), IRON_T)
fm.box((-0.54, -0.82, 0.16), (0.54, -0.20, 0.21), SOOT_T)
for gx in (-0.32, -0.16, 0.0, 0.16, 0.32):
    fm.box((gx - 0.018, -0.66, 0.21), (gx + 0.018, -0.34, 0.27), IRON_T)
for ex, ey, er in ((-0.20, -0.48, 0.13), (0.04, -0.46, 0.15), (0.24, -0.50, 0.11), (-0.06, -0.58, 0.09)):
    fm.box((ex - er, ey - er * 0.65, 0.21), (ex + er, ey + er * 0.65, 0.28), EMBER_T, light=1.5)
fm.rod((-0.34, -0.44, 0.31), (0.28, -0.54, 0.36), 0.055, WALNUT_T, sides=7)
fm.rod((-0.26, -0.58, 0.33), (0.30, -0.40, 0.39), 0.05, OAK_T, sides=7)
fm.box((-1.06, -0.96, 1.38), (1.06, -0.01, 1.48), WALNUT_T)
fm.box((-0.78, -0.68, 1.48), (0.78, -0.01, H - F), STONE_T)
for sx in (-0.82, 0.82):
    fm.rod((sx, -0.78, 1.48), (sx, -0.78, 1.62), 0.032, BRASS_T, sides=8)
    fm.rod((sx, -0.78, 1.62), (sx, -0.78, 1.72), 0.016, CREAM_T, sides=8)
fm.box((-1.02, -0.78, 0.0), (-0.98, -0.22, 0.02), IRON_T)
for lz in (0.19, 0.27):
    for lx in (-0.86, -0.76, -0.66):
        fm.rod((lx, -0.96, lz), (lx, -0.82, lz), 0.042, OAK_T, sides=6)
fm.rod((0.80, -0.90, 0.16), (0.80, -0.90, 0.82), 0.016, IRON_T, sides=6)
fm.rod((0.80, -0.90, 0.16), (0.80, -0.90, 0.18), 0.09, IRON_T, sides=8)
fm.rod((0.76, -0.86, 0.22), (0.76, -0.86, 0.78), 0.01, IRON_T, sides=5)
fm.rod((0.84, -0.86, 0.22), (0.84, -0.86, 0.78), 0.01, IRON_T, sides=5)
fm.solid((-1.02, -1.04, 0), (1.02, 0, 1.48))
fm.solid((-0.78, -0.68, 1.48), (0.78, 0, H - F))
fp.occupies((-1.04, -1.06, 0), (1.04, 0, H - F))
fp.mesh.make()

# Real mounted stag's head (1736 cj_stags_head) pulled forward off stone breast, clear of mantel & ridge beam!
prop_on_wall(1736, 0.0, Y0 + 0.94, 90, F + 1.32)

# ---------------------------------------------------------------------------------------------------- 2. braided rug & sculpted hide rug
rugs = sets.Set(p, 'rugs', (0, 0, F), 270, 12)
rm = rugs.mesh


def oval_rug(cx, cy, rx, ry, z, tex, segs=24, edge_tex=FOREST_T):
    pts = [(cx + rx * math.cos(2 * math.pi * i / segs), cy + ry * math.sin(2 * math.pi * i / segs), z) for i in range(segs)]
    uvs = [(0.5 + 0.49 * math.cos(2 * math.pi * i / segs), 0.5 + 0.49 * math.sin(2 * math.pi * i / segs)) for i in range(segs)]
    rm.face(pts, (0, 0, 1), tex, uv=uvs, light=1.0)
    for i in range(segs):
        j = (i + 1) % segs
        a, b = pts[i], pts[j]
        rm.face([(a[0], a[1], z - 0.008), (b[0], b[1], z - 0.008), b, a],
                (math.cos(2 * math.pi * i / segs), math.sin(2 * math.pi * i / segs), 0), edge_tex)


oval_rug(0.0, -5.60, 1.55, 1.95, 0.012, BRAID_T, segs=24, edge_tex=FOREST_T)

hcx, hcy = 0.0, -7.42
hide_outline = [
    (0.00, 0.62), (0.34, 0.58), (0.64, 0.80), (0.78, 0.54), (0.66, 0.22),
    (0.72, -0.10), (0.86, -0.44), (0.68, -0.66), (0.38, -0.50), (0.14, -0.58),
    (0.00, -0.64), (-0.14, -0.58), (-0.38, -0.50), (-0.68, -0.66), (-0.86, -0.44),
    (-0.72, -0.10), (-0.66, 0.22), (-0.78, 0.54), (-0.64, 0.80), (-0.34, 0.58),
]
h_pts = [(hcx + dx, hcy + dy, 0.014) for dx, dy in hide_outline]
h_uvs = [(0.5 + dx / 1.85, 0.5 - dy / 1.75) for dx, dy in hide_outline]
rm.face(list(reversed(h_pts)), (0, 0, 1), HIDE_T, uv=list(reversed(h_uvs)), light=1.0)
rm.make()

# ---------------------------------------------------------------------------------------------------- 3. lodge seating & coffee table
prop(1764, 0.0, -4.82, 270)          # plaid 3-seat sofa facing SOUTH toward fireplace
prop(1765, -1.62, -7.12, 330)        # matching plaid armchair angled toward fire, clear of fireplace & gun cabinet!
prop(2096, 1.78, -5.85, 225)         # rocking chair moved cleanly clear of sofa corner!

ct = sets.Set(p, 'coffee table', (0.0, -6.34, F), 270, 14)
ctm = ct.mesh
ctm.box((-0.50, -0.29, 0.40), (0.50, 0.29, 0.45), OAK_T)
for lx in (-0.42, 0.34):
    for ly in (-0.23, 0.15):
        ctm.box((lx, ly, 0.0), (lx + 0.08, ly + 0.08, 0.40), WALNUT_T)
ctm.box((-0.38, -0.18, 0.14), (0.38, 0.18, 0.17), WALNUT_T)
ctm.box((-0.34, -0.12, 0.45), (-0.08, 0.08, 0.468), FOREST_T)
ctm.box((-0.32, -0.10, 0.468), (-0.10, 0.06, 0.48), CREAM_T)
ctm.rod((0.16, -0.06, 0.45), (0.16, -0.06, 0.478), 0.045, BRASS_T, sides=10)
ctm.rod((0.32, 0.09, 0.45), (0.32, 0.09, 0.468), 0.06, IRON_T, sides=8)
ctm.solid((-0.50, -0.29, 0), (0.50, 0.29, 0.45))
ct.occupies((-0.50, -0.29, 0), (0.50, 0.29, 0.50))
ctm.make()
sets.cup(p, (0.04, -6.24, F + 0.45), 210, (198, 188, 166), mug=True, seed=15)

# Small side table next to sofa with single antler table lamp
st = sets.Set(p, 'side table', (1.42, -4.75, F), 270, 16)
stm = st.mesh
stm.box((-0.26, -0.26, 0.52), (0.26, 0.26, 0.56), OAK_T)
for lx in (-0.22, 0.16):
    for ly in (-0.22, 0.16):
        stm.box((lx, ly, 0.0), (lx + 0.055, ly + 0.055, 0.52), WALNUT_T)
stm.rod((0, 0, 0.56), (0, 0, 0.60), 0.10, WALNUT_T, sides=10)
stm.rod((-0.02, 0, 0.59), (0.06, 0.05, 0.78), 0.018, ANTLER_T, sides=6)
stm.rod((0.02, 0, 0.59), (-0.06, -0.04, 0.77), 0.018, ANTLER_T, sides=6)
stm.rod((0.0, 0, 0.60), (0.0, 0, 0.80), 0.016, BRASS_T, sides=6)
stm.rod((0, 0, 0.78), (0, 0, 0.96), 0.145, SHADE_T, sides=12, end_radius=0.105)
stm.solid((-0.26, -0.26, 0), (0.26, 0.26, 0.56))
st.occupies((-0.26, -0.26, 0), (0.26, 0.26, 0.98))
stm.make()

# ---------------------------------------------------------------------------------------------------- 4. tall glass-front gun cabinet + ammo cupboard
gc = sets.Set(p, 'gun cabinet', (X0, -6.22, F), 0, 18)
gm = gc.mesh
gm.box((-0.66, -0.42, 0.0), (0.66, -0.01, 0.72), OAK_T)
gm.box((-0.68, -0.44, 0.72), (0.68, -0.01, 0.77), WALNUT_T)
for dx in (-0.31, 0.31):
    gm.box((dx - 0.28, -0.435, 0.12), (dx + 0.28, -0.415, 0.64), WALNUT_T)
    gm.rod((dx + (0.20 if dx < 0 else -0.20), -0.445, 0.42), (dx + (0.20 if dx < 0 else -0.20), -0.445, 0.50), 0.016, BRASS_T, sides=6)
gm.box((-0.66, -0.06, 0.77), (0.66, -0.01, 2.02), BAIZE_T)
gm.box((-0.66, -0.40, 0.77), (-0.58, -0.01, 2.02), WALNUT_T)
gm.box((0.58, -0.40, 0.77), (0.66, -0.01, 2.02), WALNUT_T)
gm.box((-0.68, -0.42, 2.00), (0.68, -0.01, 2.10), WALNUT_T)
gm.box((-0.03, -0.40, 0.77), (0.03, -0.36, 2.00), WALNUT_T)
for dx in (-0.07, 0.07):
    gm.rod((dx, -0.42, 1.32), (dx, -0.42, 1.36), 0.015, BRASS_T, sides=6)
gm.box((-0.56, -0.28, 0.80), (0.56, -0.10, 0.86), OAK_T)
gm.box((-0.56, -0.26, 1.48), (0.56, -0.08, 1.54), OAK_T)
for rx, barrel_h, scope in ((-0.40, 1.88, True), (-0.18, 1.82, False), (0.20, 1.92, True), (0.42, 1.78, False)):
    gm.box((rx - 0.032, -0.22, 0.86), (rx + 0.032, -0.14, 1.24), WALNUT_T)
    gm.box((rx - 0.024, -0.22, 1.24), (rx + 0.024, -0.17, 1.48), OAK_T)
    gm.rod((rx, -0.19, 1.22), (rx, -0.19, barrel_h), 0.014, IRON_T, sides=7)
    if scope:
        gm.rod((rx, -0.23, 1.28), (rx, -0.23, 1.54), 0.019, IRON_T, sides=7)
gm.solid((-0.66, -0.42, 0), (0.66, 0, 2.10))
gc.occupies((-0.66, -0.44, 0), (0.66, 0, 2.12))
gm.make()

gg = sets.Set(p, 'gun cabinet glass', (X0, -6.22, F), 0, 19)
gg.mesh.face([(-0.58, -0.39, 0.77), (0.58, -0.39, 0.77), (0.58, -0.39, 2.00), (-0.58, -0.39, 2.00)],
             (0, -1, 0), 'a51_glass', (215, 224, 230), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
gg.mesh.make(glass=True)

prop(2046, X0 + 0.19, -4.83, 0)
prop(2042, X0 + 0.36, -5.45, 20, collide=False)
prop(2040, X0 + 0.18, -4.80, 0, z=F + 1.07, collide=False)
prop(2038, X0 + 0.22, -5.05, 18, z=F + 1.07, collide=False)

# ---------------------------------------------------------------------------------------------------- 5. fly-tying workbench
ft = sets.Set(p, 'fly tying bench', (X1, -7.22, F), 180, 22)
ftm = ft.mesh
ftm.box((-0.81, -0.72, 0.70), (0.81, -0.02, 0.74), PINE_T)
ftm.box((-0.78, -0.68, 0.56), (0.78, -0.04, 0.70), OAK_T)
for lx in (-0.75, 0.67):
    for ly in (-0.66, -0.10):
        ftm.box((lx, ly, 0.0), (lx + 0.075, ly + 0.075, 0.56), WALNUT_T)
for dx in (-0.42, 0.42):
    ftm.box((dx - 0.28, -0.70, 0.59), (dx + 0.28, -0.675, 0.68), WALNUT_T)
    ftm.rod((dx, -0.71, 0.635), (dx, -0.71, 0.65), 0.015, BRASS_T, sides=6)
# Brass fly-tying vise + feathered fly
ftm.box((-0.04, -0.70, 0.72), (0.04, -0.62, 0.78), IRON_T)
ftm.rod((0.0, -0.66, 0.78), (0.0, -0.64, 0.96), 0.014, BRASS_T, sides=8)
ftm.rod((0.0, -0.64, 0.94), (0.08, -0.58, 0.99), 0.011, BRASS_T, sides=6)
ftm.rod((0.08, -0.58, 0.99), (0.14, -0.58, 0.99), 0.015, BURG_T, sides=6)
# Colorful thread bobbin spools
ftm.box((-0.68, -0.26, 0.74), (-0.18, -0.10, 0.77), WALNUT_T)
for i, stex in enumerate((BURG_T, FOREST_T, IRON_T, BRASS_T, CREAM_T, SLATE_T)):
    sx = -0.62 + i * 0.075
    ftm.rod((sx, -0.18, 0.77), (sx, -0.18, 0.835), 0.022, stex, sides=8)
    ftm.rod((sx, -0.18, 0.835), (sx, -0.18, 0.843), 0.025, WALNUT_T, sides=8)
# Open green metal tackle box
ftm.box((0.28, -0.44, 0.74), (0.68, -0.18, 0.88), FOREST_T)
ftm.box((0.28, -0.18, 0.88), (0.68, -0.06, 1.06), FOREST_T)
ftm.box((0.30, -0.42, 0.88), (0.66, -0.20, 0.90), STEEL_T)
# Feather jar
ftm.rod((-0.44, -0.46, 0.74), (-0.44, -0.46, 0.86), 0.04, STEEL_T, sides=8)
ftm.rod((-0.44, -0.46, 0.86), (-0.40, -0.44, 0.97), 0.012, OAK_T, sides=5)
ftm.rod((-0.44, -0.46, 0.86), (-0.47, -0.48, 0.96), 0.010, CREAM_T, sides=5)
ftm.solid((-0.81, -0.72, 0), (0.81, 0, 0.74))
ft.occupies((-0.81, -0.72, 0), (0.81, 0, 1.10))
ftm.make()
prop(2196, X1 - 0.25, -7.75, 180, z=F + 0.74, collide=False)
prop(1720, X1 - 1.15, -7.22, 0, collide=False)

# ---------------------------------------------------------------------------------------------------- 6. big white chest freezer & cooler
frz = sets.Set(p, 'chest freezer', (-1.08, Y1, F), 270, 26)
fzm = frz.mesh
fzm.box((-0.82, -0.74, 0.04), (0.82, -0.02, 0.80), WHITE_T)
fzm.box((-0.80, -0.72, 0.0), (0.80, -0.04, 0.04), IRON_T)
fzm.box((-0.83, -0.75, 0.80), (0.83, -0.02, 0.89), WHITE_T)
fzm.box((-0.825, -0.746, 0.784), (0.825, -0.02, 0.80), SLATE_T)
fzm.box((-0.24, -0.77, 0.71), (0.24, -0.74, 0.77), STEEL_T)
fzm.face([(-0.76, -0.744, 0.44), (0.76, -0.744, 0.44), (0.76, -0.744, 0.68), (-0.76, -0.744, 0.68)],
         (0, -1, 0), FREEZER_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
fzm.rod((0.64, -0.742, 0.66), (0.64, -0.76, 0.66), 0.04, IRON_T, sides=8)
fzm.solid((-0.83, -0.75, 0), (0.83, 0, 0.89))
frz.occupies((-0.83, -0.75, 0), (0.83, 0, 0.94))
fzm.make()

clr = sets.Set(p, 'cooler box', (-2.30, Y1, F), 270, 27)
clm = clr.mesh
clm.box((-0.30, -0.44, 0.0), (0.30, -0.04, 0.36), BURG_T)
clm.box((-0.31, -0.45, 0.36), (0.31, -0.03, 0.44), CREAM_T)
clm.box((-0.08, -0.46, 0.28), (0.08, -0.44, 0.35), WHITE_T)
clm.solid((-0.31, -0.45, 0), (0.31, 0, 0.44))
clr.occupies((-0.31, -0.45, 0), (0.31, 0, 0.48))
clm.make()

# ---------------------------------------------------------------------------------------------------- 7. mudroom: boots, hanging chest waders, jacket & rods
mr = sets.Set(p, 'mudroom rack', (1.42, Y1, F), 270, 28)
mrm = mr.mesh
mrm.box((-0.94, -0.44, 0.42), (0.94, -0.03, 0.46), PINE_T)
for lx in (-0.88, -0.03, 0.82):
    mrm.box((lx, -0.40, 0.0), (lx + 0.06, -0.06, 0.42), WALNUT_T)
mrm.box((-0.82, -0.42, 0.0), (0.82, -0.06, 0.035), IRON_T)
# Muddy brown leather boots
for bx in (-0.56, -0.40):
    mrm.box((bx - 0.055, -0.36, 0.035), (bx + 0.055, -0.14, 0.13), BOOT_BRN_T)
    mrm.box((bx - 0.052, -0.24, 0.13), (bx + 0.052, -0.12, 0.28), BOOT_BRN_T)
# Tall dark-green rubber fishing boots
for bx in (-0.12, 0.04):
    mrm.box((bx - 0.058, -0.37, 0.035), (bx + 0.058, -0.13, 0.13), BOOT_GRN_T)
    mrm.box((bx - 0.055, -0.25, 0.13), (bx + 0.055, -0.12, 0.36), BOOT_GRN_T)
# Worn tan work boots
for bx in (0.36, 0.52):
    mrm.box((bx - 0.055, -0.36, 0.035), (bx + 0.055, -0.15, 0.12), BOOT_TAN_T)
    mrm.box((bx - 0.052, -0.24, 0.12), (bx + 0.052, -0.13, 0.24), BOOT_TAN_T)
# Pegboard rail
mrm.box((-0.92, -0.07, 1.64), (0.92, -0.01, 1.76), WALNUT_T)
for px in (-0.68, -0.22, 0.24, 0.66):
    mrm.rod((px, -0.07, 1.70), (px, -0.14, 1.72), 0.016, OAK_T, sides=6)
# Hanging olive neoprene chest waders with dark straps, brass buckles & rubber boots
mrm.box((-0.44, -0.13, 1.24), (-0.02, -0.05, 1.60), OLIVE_T)
mrm.box((-0.36, -0.145, 1.38), (-0.10, -0.13, 1.50), BOOT_GRN_T)  # chest pocket
mrm.box((-0.42, -0.11, 1.60), (-0.36, -0.06, 1.71), IRON_T)
mrm.box((-0.10, -0.11, 1.60), (-0.04, -0.06, 1.71), IRON_T)
mrm.box((-0.42, -0.135, 1.57), (-0.36, -0.11, 1.61), BRASS_T)     # buckles
mrm.box((-0.10, -0.135, 1.57), (-0.04, -0.11, 1.61), BRASS_T)
mrm.box((-0.44, -0.13, 0.72), (-0.25, -0.05, 1.24), OLIVE_T)
mrm.box((-0.25, -0.135, 0.72), (-0.21, -0.05, 1.22), IRON_T)         # clear seam between hanging legs
mrm.box((-0.21, -0.13, 0.72), (-0.02, -0.05, 1.24), OLIVE_T)
mrm.box((-0.45, -0.24, 0.62), (-0.24, -0.05, 0.73), BOOT_GRN_T)
mrm.box((-0.22, -0.24, 0.62), (-0.01, -0.05, 0.73), BOOT_GRN_T)
# Hanging plaid flannel hunting jacket
mrm.box((0.20, -0.14, 0.96), (0.58, -0.05, 1.62), PLAID_T, fit=True)
mrm.box((0.12, -0.13, 1.08), (0.20, -0.06, 1.56), PLAID_T, fit=True)
mrm.box((0.58, -0.13, 1.08), (0.66, -0.06, 1.56), PLAID_T, fit=True)
# Canvas cap on left peg
mrm.rod((-0.68, -0.13, 1.68), (-0.68, -0.13, 1.76), 0.085, BOOT_TAN_T, sides=8)
mrm.box((-0.74, -0.24, 1.67), (-0.62, -0.12, 1.70), BOOT_BRN_T)
mrm.solid((-0.94, -0.44, 0), (0.94, 0, 0.46))
mr.occupies((-0.94, -0.44, 0), (0.94, 0, 1.80))
mrm.make()

# Wooden corner fishing-rod stand with 3 tall rods (south of front door, clear of swing!)
rs = sets.Set(p, 'rod stand', (X1 - 0.19, 0.25, F), 180, 29)
rsm = rs.mesh
rsm.box((-0.24, -0.24, 0.0), (0.24, -0.02, 0.08), WALNUT_T)
rsm.box((-0.22, -0.22, 0.56), (0.22, -0.04, 0.62), WALNUT_T)
rsm.box((-0.22, -0.07, 0.08), (-0.17, -0.02, 0.56), OAK_T)
rsm.box((0.17, -0.07, 0.08), (0.22, -0.02, 0.56), OAK_T)
for rx, rtex, rlen in ((-0.13, PINE_T, 2.15), (0.0, FOREST_T, 2.02), (0.13, OAK_T, 2.22)):
    rsm.rod((rx, -0.13, 0.08), (rx, -0.13, 0.34), 0.020, ANTLER_T, sides=7)
    rsm.rod((rx, -0.13, 0.34), (rx, -0.11, rlen), 0.011, rtex, sides=6, end_radius=0.004)
    rsm.rod((rx + 0.035, -0.13, 0.28), (rx + 0.035, -0.13, 0.34), 0.032, BRASS_T, sides=8)
rsm.solid((-0.24, -0.24, 0), (0.24, 0, 0.62))
rs.occupies((-0.24, -0.24, 0), (0.24, 0, 2.24))
rsm.make()

# ---------------------------------------------------------------------------------------------------- 8. compact camp kitchenette
kt = sets.Set(p, 'kitchenette', (X0, -3.36, F), 0, 32)
km = kt.mesh
km.box((-0.88, -0.66, 0.0), (0.88, -0.02, 0.86), OAK_T)
km.box((-0.88, -0.68, 0.0), (0.88, -0.65, 0.10), WALNUT_T)
for dx in (-0.54, 0.0, 0.54):
    km.box((dx - 0.24, -0.675, 0.16), (dx + 0.24, -0.655, 0.78), WALNUT_T)
    km.rod((dx + 0.16, -0.69, 0.52), (dx + 0.16, -0.69, 0.60), 0.014, BRASS_T, sides=6)
km.box((-0.90, -0.70, 0.86), (0.90, -0.02, 0.90), SLATE_T)
km.box((0.20, -0.54, 0.90), (0.72, -0.16, 0.914), STEEL_T)
km.rod((0.46, -0.35, 0.914), (0.46, -0.35, 0.92), 0.036, IRON_T, sides=8)
km.box((-0.78, -0.56, 0.90), (-0.18, -0.14, 0.95), IRON_T)
for bx in (-0.63, -0.33):
    km.rod((bx, -0.35, 0.95), (bx, -0.35, 0.968), 0.095, SLATE_T, sides=10)
km.rod((-0.63, -0.35, 0.968), (-0.63, -0.35, 1.02), 0.125, IRON_T, sides=12)
km.rod((-0.63, -0.47, 1.00), (-0.63, -0.66, 1.02), 0.018, IRON_T, sides=6)
km.rod((-0.33, -0.35, 0.968), (-0.33, -0.35, 1.15), 0.068, STEEL_T, sides=10)
km.rod((-0.33, -0.35, 1.15), (-0.33, -0.35, 1.18), 0.02, IRON_T, sides=8)
km.box((-0.82, -0.28, 1.56), (0.82, -0.02, 1.60), WALNUT_T)
for cx, h, tex in ((-0.62, 0.16, BURG_T), (-0.42, 0.18, CREAM_T), (-0.20, 0.15, FOREST_T), (0.14, 0.24, BURG_T), (0.40, 0.17, BRASS_T)):
    km.rod((cx, -0.15, 1.60), (cx, -0.15, 1.60 + h), 0.056, tex, sides=9)
km.solid((-0.90, -0.70, 0), (0.90, 0, 0.90))
kt.occupies((-0.90, -0.70, 0), (0.90, 0, 1.92))
km.make()
sets.tap(p, (X0 + 0.14, -3.82, F + 0.90), 0, seed=33)

# ---------------------------------------------------------------------------------------------------- 9. pine dining & map table
mt = sets.Set(p, 'map table', (1.58, -2.95, F), 270, 36)
mtm = mt.mesh
mtm.box((-0.44, -0.74, 0.70), (0.44, 0.74, 0.745), PINE_T)
for lx in (-0.38, 0.31):
    for ly in (-0.66, 0.59):
        mtm.box((lx, ly, 0.0), (lx + 0.07, ly + 0.07, 0.70), WALNUT_T)
mtm.face([(-0.34, -0.44, 0.748), (0.34, -0.44, 0.748), (0.34, 0.10, 0.748), (-0.34, 0.10, 0.748)],
         (0, 0, 1), TMAP_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
mtm.rod((0.18, 0.38, 0.745), (0.18, 0.38, 0.84), 0.068, BRASS_T, sides=10)
mtm.rod((0.18, 0.38, 0.84), (0.18, 0.38, 0.96), 0.052, SHADE_T, sides=10)
mtm.rod((0.18, 0.38, 0.96), (0.18, 0.38, 1.00), 0.072, BRASS_T, sides=10)
mtm.rod((-0.18, 0.42, 0.745), (-0.18, 0.42, 0.76), 0.115, CREAM_T, sides=10)
mtm.solid((-0.44, -0.74, 0), (0.44, 0.74, 0.745))
mt.occupies((-0.44, -0.74, 0), (0.44, 0.74, 1.02))
mtm.make()
sets.cup(p, (1.28, -2.35, F + 0.745), 180, (54, 88, 62), mug=True, seed=37)
sets.cup(p, (1.88, -3.50, F + 0.745), 0, (148, 52, 44), mug=True, seed=38)
prop(1720, 1.58, -1.86, 270, collide=False)
prop(1720, 1.58, -4.04, 90, collide=False)
prop(1720, 0.78, -2.95, 0, collide=False)

# ---------------------------------------------------------------------------------------------------- 10. sculpted 3D trophy fish plaques (+ 1 minnow joke!)
def trophy_fish(x, y, z, facing, fish_tex, fin_tex, plaq_tex, length=0.88, height=0.34, name='fish'):
    s = sets.Set(p, 'trophy ' + name, (x, y, F), facing, len(name) * 11)
    fm_ = s.mesh
    dz = z - F
    # Beveled dark walnut mounting plaque (facing -y in local space)
    pw, ph = length * 0.60, height * 0.64
    fm_.box((-pw, -0.045, dz - ph), (pw, -0.005, dz + ph), WALNUT_T)
    fm_.box((-pw + 0.025, -0.056, dz - ph + 0.025), (pw - 0.025, -0.045, dz + ph - 0.025), OAK_T)
    # Crisp brass engraved nameplate
    nw, nh = min(pw * 0.88, 0.25), 0.064
    fm_.face([(-nw, -0.063, dz - ph + 0.022), (nw, -0.063, dz - ph + 0.022),
              (nw, -0.063, dz - ph + 0.022 + nh), (-nw, -0.063, dz - ph + 0.022 + nh)],
             (0, -1, 0), plaq_tex, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    # Sculpted tapered fish silhouette (snout on +x, narrow tail stem & flared forked tail on -x)
    cy = dz + 0.032
    hl, hh = length * 0.48, height * 0.36
    # 3D arched body polygon profile extruded from plaque (y = -0.058 to -0.14)
    profile = [
        (-0.68, -0.08), (-0.42, -0.52), (0.05, -0.68), (0.52, -0.50), (0.96, -0.05),
        (0.56, 0.56), (0.05, 0.72), (-0.40, 0.52), (-0.68, 0.14),
    ]
    pts_front = [(px * hl, -0.145 + (0.035 if abs(px) > 0.5 else 0.0), cy + pz * hh) for px, pz in profile]
    uvs = [((px + 0.7) / 1.7, 0.5 - pz * 0.55) for px, pz in profile]
    fm_.face(pts_front, (0, -1, 0), fish_tex, uv=uvs, light=1.0)
    # Extrude rounded sides back to plaque
    for i in range(len(profile)):
        j = (i + 1) % len(profile)
        a, b = pts_front[i], pts_front[j]
        a0, b0 = (a[0], -0.056, a[2]), (b[0], -0.056, b[2])
        fm_.face([a0, b0, b, a], (b[2] - a[2], 0, a[0] - b[0]), fish_tex,
                 uv=[uvs[i], uvs[j], uvs[j], uvs[i]], light=0.85)
    # Flared forked tail fin on left
    tail = [(-0.66, cy + 0.04 * hh), (-1.02, cy + 0.62 * hh), (-0.88, cy + 0.02 * hh), (-1.02, cy - 0.58 * hh), (-0.66, cy - 0.04 * hh)]
    fm_.face([(tx * hl, -0.105, tz) for tx, tz in tail], (0, -1, 0), fin_tex, light=1.0)
    # Arched dorsal fin ridge on top
    dorsal = [(-0.34, cy + 0.50 * hh), (-0.10, cy + 1.02 * hh), (0.22, cy + 0.86 * hh), (0.36, cy + 0.56 * hh)]
    fm_.face([(dx * hl, -0.105, dz_) for dx, dz_ in dorsal], (0, -1, 0), fin_tex, light=1.0)
    fm_.make()


trophy_fish(-1.08, Y1 - 0.01, 1.98, 270, BASS_T, FOREST_T, 'hb_plaq_b', length=0.92, height=0.40, name='bass')
trophy_fish(X1 - 0.01, -0.46, 1.92, 180, TROUT_T, OLIVE_T, 'hb_plaq_t', length=0.80, height=0.36, name='trout')
trophy_fish(X0 + 0.01, -3.36, 2.38, 0, PIKE_T, OLIVE_T, 'hb_plaq_p', length=1.02, height=0.36, name='pike')
# The ONE small joke in the bungalow: a tiny minnow mounted on a serious plaque beside the giant pike
trophy_fish(X0 + 0.01, -2.56, 1.96, 0, MINNOW_T, SLATE_T, 'hb_plaq_m', length=0.26, height=0.18, name='minnow')


def hang(x, y, z, facing, tex, w, h, name):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 40)
    s.mesh.box((-w / 2 - 0.025, -0.028, z - F - h / 2 - 0.025), (w / 2 + 0.025, -0.004, z - F + h / 2 + 0.025), WALNUT_T)
    s.mesh.face([(-w / 2, -0.032, z - F - h / 2), (w / 2, -0.032, z - F - h / 2),
                 (w / 2, -0.032, z - F + h / 2), (-w / 2, -0.032, z - F + h / 2)],
                (0, -1, 0), tex, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


hang(X1 - 0.01, -5.36, 1.72, 180, FLYCHART_T, 0.86, 0.48, 'flychart')
hang(X0 + 0.01, -0.58, 1.72, 0, CAL_T, 0.48, 0.48, 'calendar')
sets.picture(p, (X1, -5.36, F), 180, image=pictures.state_map((-600, -1400), (1400, 200), (512, 512)),
             width=0.88, height=0.62, z=2.40, mount=0.025, frame=WALNUT)
sets.picture(p, (X0, -0.58, F), 0, image=pictures.photo(local(12.0, -4.0, 2.0), local(-10.0, 2.0, 1.8), (512, 256)),
             width=0.72, height=0.48, z=2.36, mount=0.025, frame=WALNUT)

# ---------------------------------------------------------------------------------------------------- 11. hero antler chandelier & warm iron lanterns
ant = sets.Set(p, 'antler chandelier', (0.0, -5.65, H - 0.17), 270, 50)
am = ant.mesh
am.rod((0, 0, 0.0), (0, 0, -0.44), 0.014, IRON_T, sides=6)
am.rod((0, 0, -0.44), (0, 0, -0.48), 0.08, IRON_T, sides=8)
R = 0.46
for i in range(6):
    a0, a1 = 2 * math.pi * i / 6, 2 * math.pi * (i + 1) / 6
    p0 = (R * math.cos(a0), R * math.sin(a0), -0.78)
    p1 = (R * math.cos(a1), R * math.sin(a1), -0.78)
    am.rod(p0, p1, 0.016, IRON_T, sides=6)
    am.rod((0, 0, -0.46), p0, 0.010, IRON_T, sides=5)
    mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, -0.74)
    out = (mid[0] * 1.32, mid[1] * 1.32, -0.58)
    tip = (mid[0] * 1.48, mid[1] * 1.48, -0.46)
    tine = (mid[0] * 1.15, mid[1] * 1.15, -0.50)
    am.rod(mid, out, 0.022, ANTLER_T, sides=6, end_radius=0.014)
    am.rod(out, tip, 0.014, ANTLER_T, sides=5, end_radius=0.007)
    am.rod(out, tine, 0.012, ANTLER_T, sides=5, end_radius=0.006)
    am.rod((p0[0], p0[1], -0.78), (p0[0], p0[1], -0.73), 0.048, IRON_T, sides=8)
    am.rod((p0[0], p0[1], -0.73), (p0[0], p0[1], -0.59), 0.056, SHADE_T, sides=9, end_radius=0.042)
am.make()

for lx, ly in ((0.0, 1.28), (1.35, -2.95)):
    ln = sets.Set(p, 'lantern %.1f' % ly, (lx, ly, H), 270, 52)
    ln.mesh.rod((0, 0, 0.0), (0, 0, -0.34), 0.012, IRON_T, sides=6)
    ln.mesh.rod((0, 0, -0.34), (0, 0, -0.39), 0.14, IRON_T, sides=10, end_radius=0.17)
    ln.mesh.rod((0, 0, -0.39), (0, 0, -0.56), 0.10, SHADE_T, sides=10)
    ln.mesh.rod((0, 0, -0.56), (0, 0, -0.59), 0.115, IRON_T, sides=10)
    ln.mesh.make()

mats = sets.Set(p, 'doormats', (0, 0, F), 270, 60)
mats.mesh.face([(X1 - 0.86, DOOR_F_C - 0.50, 0.006), (X1 - 0.06, DOOR_F_C - 0.50, 0.006),
                (X1 - 0.06, DOOR_F_C + 0.50, 0.006), (X1 - 0.86, DOOR_F_C + 0.50, 0.006)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(X0 + 0.06, DOOR_B_LEAF[0], 0.006), (X0 + 0.86, DOOR_B_LEAF[0], 0.006),
                (X0 + 0.86, DOOR_B_LEAF[1], 0.006), (X0 + 0.06, DOOR_B_LEAF[1], 0.006)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# ---------------------------------------------------------------------------------------------------- 12. life.Home (3 residents)
h = life.Home(p)
h.point('street', 14.8, -1.00, -1.45)
h.point('gate', 12.6, -1.00, -1.32)
h.point('lawn', 7.2, 1.28, -0.32)
h.point('porch', 4.10, 1.28, 0.50)
h.point('entry', 1.75, 1.28, F)
h.point('mud_spot', 1.42, 2.25, F)
h.point('mid', 0.05, 0.30, F)
h.point('spine_n', 0.05, -1.50, F)
h.point('table_n', 1.58, -1.10, F)
h.point('spine_m', 0.05, -2.95, F)
h.point('hall_w', -1.45, -3.36, F)
h.point('east_s', 0.95, -5.85, F)
h.point('sofa_pt', -0.25, -5.70, F)
h.point('sw_corner', -0.80, -5.80, F)
h.point('fly_pt', 1.15, -7.85, F)
h.point('west_aisle', -1.55, -4.40, F)
h.point('gun_spot', -1.55, -5.50, F)
h.point('hearth', -0.55, -7.40, F)

h.link('street', 'gate', 'lawn', 'porch', 'entry', 'mud_spot')
h.link('entry', 'mid', 'spine_n', 'table_n')
h.link('spine_n', 'spine_m', 'hall_w', 'west_aisle', 'gun_spot', 'sw_corner')
h.link('sw_corner', 'sofa_pt')
h.link('hearth', 'fly_pt')
h.link('east_s', 'sofa_pt')
h.link('east_s', 'fly_pt')
h.away(15.5, -18.0, -1.45)
h.away_during('TRIA', 'CAT1')

h.spot('sofa', 'sofa_pt', (-0.25, -4.82), (0, -1), 'lounge', F, up=0.02)
h.spot('rocker', 'east_s', (1.78, -5.85), (-0.7, -0.7), 'sit', F, up=0.08)
h.spot('armchair', 'hearth', (-1.62, -7.12), (0.86, -0.5), 'sit', F, up=0.08)
h.spot('fly_bench', 'fly_pt', (1.42, -7.85), (0.7, 0.7), 'look', F)
h.spot('map_n', 'table_n', (1.58, -1.35), (0, -1), 'look', F)
h.spot('map_w', 'spine_m', (0.18, -2.95), (1, 0), 'look', F)
h.spot('kitchen', 'hall_w', (-1.92, -3.36), (-1, 0), 'wash', F)
h.spot('guns', 'gun_spot', (-1.85, -6.22), (-1, 0), 'look', F)
h.spot('waders', 'mud_spot', (1.42, 2.45), (0, 1), 'look', F)

# Zero overlapping spots or duplicate animations at any hour!
h.person(158, 'man',   {6: 'map_n', 8: 'out', 14: 'guns', 17: 'armchair', 19: 'rocker', 21: 'sofa'})
h.person(196, 'woman', {6: 'kitchen', 9: 'map_w', 12: 'out', 16: 'sofa', 19: 'map_w', 21: 'kitchen'})
h.person(161, 'man',   {7: 'waders', 9: 'out', 16: 'waders', 18: 'fly_bench', 20: 'out', 21: 'armchair'})

# ---------------------------------------------------------------------------------------------------- indoor zone, openings & goals
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, 0.2), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.HunterBlueberry]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

p.street = local(4.10, 1.28, 0.50 + 0.12)
p.opening((X1, DOOR_F[0], F), (3.22, DOOR_F[1], DOOR_F[2]), axis=0)
p.opening((-3.00, DOOR_B_LEAF[0], F), (X0, DOOR_B_LEAF[1], DOOR_F[2]), axis=0)
p.opening((-3.00, DOOR_B_FIXED[0] + 0.03, F + 0.06), (X0, DOOR_B_FIXED[1] - 0.03, DOOR_F[2]), axis=0)
for w in (FRONT_W1, FRONT_W2):
    p.opening((X1, w[0], w[2]), (3.00, w[1], w[3]), axis=0)
for w in (BACK_W1, BACK_W_HIGH, BACK_W2):
    p.opening((-3.00, w[0], w[2]), (X0, w[1], w[3]), axis=0)
for w in (SOUTH_W1, SOUTH_W2):
    p.opening((w[0], -9.344, w[2]), (w[1], Y0, w[3]), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (1.75, 1.28),
    'back patio inside': (-1.75, 0.85),
    'back patio outside': (-4.20, 0.85),
    'chest freezer': (-1.08, 2.05),
    'mudroom boots': (1.42, 2.25),
    'map table': (0.05, -2.95),
    'kitchenette': (-1.55, -3.36),
    'gun cabinet': (-1.75, -6.22),
    'fireplace': (0.0, -7.25),
    'fly tying bench': (1.15, -7.22),
    'lounge': (0.05, -3.80),
}.items()}

EYES = [local(*q) for q in (
    (1.75, 1.28, F + 1.65), (-1.65, 1.0, F + 1.65), (0.0, 0.2, F + 1.65), (0.0, -2.5, F + 1.65),
    (-1.4, -3.2, F + 1.65), (0.0, -4.0, F + 1.65), (0.0, -7.0, F + 1.65), (-1.5, -6.2, F + 1.65),
    (1.2, -6.8, F + 1.65), (1.0, 2.0, F + 1.65), (-1.0, 1.8, F + 1.65), (1.8, -4.6, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((18.5, 0.8, 1.8), (2.9, -1.5, 1.9), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((0.0, -3.0, 18.0), (0.0, -2.97, 0.0), (1280, 800), 50, cut=B.position[2] + 2.86)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((2.15, 0.65, F + 1.68), (-0.45, -6.80, F + 1.25), (1280, 800), 78)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-1.35, -7.55, F + 1.62), (0.55, 0.65, F + 1.15), (1280, 800), 78)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    hearth = look((1.55, -5.85, F + 1.55), (-0.55, -8.85, F + 1.45), (1280, 800), 76)
    hearth.save(os.path.join(folder, 'hearth.png'))
    mud = look((-1.65, -0.55, F + 1.58), (0.75, 3.05, F + 1.10), (1280, 800), 78)
    mud.save(os.path.join(folder, 'mudroom.png'))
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
