"""White Rose Chapel in Las Venturas: the west half and north wing of wddngchpl02_lvs.

A round-the-clock 1992 Las Venturas walk-in wedding chapel in antique white, brushed gold, and dusty rose:
- Vaulted A-frame nave following the real roof pitch, lit by the real west Gothic triple arched window and three tiered gold chandeliers.
- Plush dusty-pink carpet with a deeper rose aisle runner lined in brass trim leading to a two-step carpeted altar dais.
- Glowing heart-shaped arch with 26 warm marquee bulbs, silk roses, gold garlands, and draped ivory backdrop curtains.
- Four-row chapel seating with custom white-and-gold chairs and silk aisle bouquets (wide 2.08 m center aisle and clear side aisles).
- Self-playing electric pipe organ with stacked keyboards, brass pipe rack, perforated player roll, and "BRIDAL MARCH" sheet music.
- Tiny office in the north wing (real Gothic window looking north) with a garment rack of rental veils and tuxedo jackets,
  a cream-and-gold clerk desk with marriage certificates and brass cash box, a by-the-minute price list, and booking calendar.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import scene
import sets
import txd
from place import Place

p = Place('QuickWeddingLV', 'wddngchpl02_lvs', (2505, 921), 102320, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# ---------------------------------------------------------------------------------------------------- dimensions
# Frame of wddngchpl02_lvs (rotation = 0, world pos = 2505.445, 921.242, 19.016).
# Flat ground wdngchplgrnd01_lvs sits at local z = -8.9922 everywhere under nave and north wing.
GROUND_Z = -8.9922
F = -8.93                          # +6.2 cm above ground everywhere

# Main chapel nave (west half of the 30.8 m chapel building)
X0, X1 = -13.50, -1.70             # 11.80 m long interior (west facade door plane at -13.594)
Y0, Y1 = -7.08, 1.56               # 8.64 m wide interior (outer walls -7.27 and +1.74)
YC = -2.76                         # center of double doors (-4.266..-1.266) and roof ridge (-2.78)

# Vaulted A-frame ceiling (stays comfortably inside exterior shingles6 roof at every point)
EAVE_Z = -6.34                     # 2.59 m above floor at side walls
HIGH_Z = -3.12                     # 5.81 m above floor (clears west Gothic window top -3.266 + keeps rafters inside!)
# At HIGH_Z = -3.12, interior sloped faces stay safely >35 cm inside exterior shingles6.
RIDGE_Y0, RIDGE_Y1 = -5.06, -0.46

# West double doors (wddngchapeldoor01_128: x = -13.594, y = -4.266..-1.266, z = -8.992..-6.344)
# We hang two slim-framed glass 'portal' doors (0.95 x 2.10 m each = 1.90 m wide, clear 24 cm below canopy!)
DOOR_RAW = (-4.266, -1.266, -6.344)
PDOOR_Y0, PDOOR_Y1 = YC - 0.95, YC + 0.95   # -3.71 .. -1.81
DOOR_OPEN_Z = F + 2.10                       # -6.83 (clears canopy collision at -6.59!)

# West Gothic triple window above canopy (wddngchapelwndw02: x = -14.078, y = -3.766..-1.750, z = -5.859..-3.266)
W_WIN_Y0, W_WIN_Y1 = -3.766, -1.750
W_WIN_Z0, W_WIN_Z1 = -5.859, -3.266
W_WIN_X = -14.01

# North wing = tiny chapel office (pickup2 is outside at x=-5.445, y=3.758 -> keep OFF_X1 <= -7.45 for 2.0 m clearance!)
OFF_X0, OFF_X1 = -11.40, -7.45     # 3.95 m wide (outer west -11.57, outer east -6.83)
OFF_Y0, OFF_Y1 = 1.56, 6.78        # 5.22 m deep from nave north wall to north gable window (-6.95)
OFF_EAVE_Z = -6.18                 # 2.75 m at side walls (safely inside shingles6 eaves -5.83/-5.77)
OFF_HIGH_Z = -4.40                 # 4.53 m flat ridge strip (clears north Gothic window top -5.469)
OFF_RX0, OFF_RX1 = -10.05, -8.35   # sloped ceiling shoulders inside north wing gable

# Archway connecting nave and tiny office (wide 1.44 m clear passage)
ARCH_X0, ARCH_X1 = -9.96, -8.52
ARCH_Z1 = F + 2.24

# North Gothic triple window in office (wddngchapelwndw02: x = -10.102..-8.234, y = 6.953, z = -7.242..-5.469)
N_WIN_X0, N_WIN_X1 = -10.102, -8.234
N_WIN_Z0, N_WIN_Z1 = -7.242, -5.469
N_WIN_Y = 6.90

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def make_noise(size, base, spread, seed=0):
    rng = np.random.RandomState(seed)
    arr = np.full((size, size, 3), base, float) + rng.normal(0, spread, (size, size, 1))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def sign_tex(name, size, bg, lines, border=None, inner=None, face='georgiab'):
    w, h = size
    img = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 32))
    if inner:
        d.rectangle((12, 12, w - 13, h - 13), outline=inner, width=max(2, h // 64))
    for y, text, tall, col in lines:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.86 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=col, anchor='mm')
    return p.texture(name, img)


# Palette: warm antique white, brushed gold, dusty rose-pink, deep berry-rose, aged walnut
IVORY = (242, 234, 218)
CREAM = (246, 239, 224)
GOLD = (206, 172, 92)
GOLD_DK = (158, 122, 54)
ROSE = (182, 118, 128)
ROSE_DK = (142, 62, 76)
INK = (46, 36, 32)
WALNUT = (108, 74, 48)
STEEL = sets.STEEL

# Plush dusty-pink 1992 chapel carpet (subtle woven fiber, single colour — avoids checked floor recipe!)
rng_c = np.random.RandomState(201)
carp = np.full((128, 128, 3), (178, 118, 126), float)
carp += rng_c.normal(0, 6.5, (128, 128, 1))
carp[::2, :, :] += 3.0
carp[:, ::4, :] -= 2.5
CARPET_T = p.texture('qw_carpet', Image.fromarray(np.clip(carp, 0, 255).astype(np.uint8)), plain=True)

# Deeper berry-rose aisle runner with woven gold edge piping
run = np.full((128, 128, 3), (138, 54, 68), float)
run += np.random.RandomState(202).normal(0, 5.0, (128, 128, 1))
run[:, 4:9] = (206, 172, 94)
run[:, 119:124] = (206, 172, 94)
run[:, 11:13] = (188, 148, 80)
run[:, 115:117] = (188, 148, 80)
RUNNER_T = p.texture('qw_runner', Image.fromarray(np.clip(run, 0, 255).astype(np.uint8)), plain=True)

# Warm antique ivory plaster wall
PLASTER_T = p.texture('qw_plaster', make_noise(64, (238, 229, 212), 3.0, 203), plain=True)

# Subtle cream painted ceiling planks (not gun_ceiling1128!)
ceil_arr = np.full((128, 128, 3), (236, 228, 210), float)
rng_cl = np.random.RandomState(204)
for x in range(0, 128, 16):
    ceil_arr[:, x:x + 16] += rng_cl.uniform(-4, 4)
    ceil_arr[:, x:x + 1] -= 18
ceil_arr += rng_cl.normal(0, 2.5, (128, 128, 1))
CEIL_T = p.texture('qw_ceil', Image.fromarray(np.clip(ceil_arr, 0, 255).astype(np.uint8)), plain=True)

# Brushed satin gold leaf / brass
gold_arr = np.full((64, 64, 3), (206, 170, 90), float)
rng_g = np.random.RandomState(205)
for y in range(64):
    gold_arr[y, :] += rng_g.uniform(-7, 7)
gold_arr += rng_g.normal(0, 3.0, (64, 64, 1))
GOLD_T = p.texture('qw_gold', Image.fromarray(np.clip(gold_arr, 0, 255).astype(np.uint8)), plain=True)

# Honey-walnut woodgrain
wood_arr = np.full((128, 128, 3), (126, 86, 54), float)
rng_w = np.random.RandomState(206)
for x in range(0, 128, 8):
    wood_arr[:, x:x + 8] += rng_w.uniform(-10, 10)
    wood_arr[:, x:x + 1] -= 14
wood_arr += rng_w.normal(0, 3.5, (128, 128, 1))
WOOD_T = p.texture('qw_wood', Image.fromarray(np.clip(wood_arr, 0, 255).astype(np.uint8)), plain=True)

# Softly pleated ivory satin curtain
curt = np.zeros((128, 128, 3), float)
for x in range(128):
    shade = 0.88 + 0.12 * math.sin(x * math.pi / 8.0)
    curt[:, x] = np.array([240, 230, 212]) * shade
curt += np.random.RandomState(207).normal(0, 2.0, (128, 128, 1))
CURT_T = p.texture('qw_curtain', Image.fromarray(np.clip(curt, 0, 255).astype(np.uint8)), plain=True)

# Ribbed burgundy-rose doormat
mat = Image.new('RGB', (64, 64), (104, 48, 56))
d_m = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    d_m.rectangle((0, i, 63, i + 3), fill=(68, 28, 34))
MAT_T = p.texture('qw_mat', mat, plain=True)

# Organ keyboard (white keys + black sharps)
keys_img = Image.new('RGB', (256, 64), (244, 240, 228))
dk = ImageDraw.Draw(keys_img)
for i in range(16):
    x = i * 16
    dk.line((x, 0, x, 63), fill=(80, 72, 64), width=1)
    if i % 7 not in (2, 6) and i < 15:
        dk.rectangle((x + 11, 0, x + 21, 36), fill=(30, 28, 26))
KEYS_T = p.texture('qw_keys', keys_img)

# Perforated player-organ paper roll
roll_img = Image.new('RGB', (128, 128), (232, 220, 192))
dr = ImageDraw.Draw(roll_img)
rng_r = np.random.RandomState(208)
for y in range(6, 124, 9):
    for _ in range(rng_r.randint(2, 6)):
        x = rng_r.randint(10, 114)
        dr.rectangle((x, y, x + 3, y + 5), fill=(52, 42, 36))
ROLL_T = p.texture('qw_roll', roll_img)

# Sheet music ("BRIDAL MARCH")
sh_img = Image.new('RGB', (256, 256), (242, 236, 218))
ds = ImageDraw.Draw(sh_img)
ds.rectangle((3, 3, 252, 252), outline=(168, 152, 128), width=2)
ds.text((128, 30), 'BRIDAL MARCH', font=font(22, 'georgiab'), fill=INK, anchor='mm')
for staff_y in (68, 128, 188):
    for dy in range(0, 25, 6):
        ds.line((18, staff_y + dy, 238, staff_y + dy), fill=(96, 88, 78), width=1)
    for nx in range(32, 226, 18):
        ny = staff_y + rng_r.randint(0, 4) * 6
        ds.ellipse((nx - 3, ny - 2, nx + 3, ny + 2), fill=INK)
        ds.line((nx + 3, ny, nx + 3, ny - 16), fill=INK, width=1)
SHEET_T = p.texture('qw_sheet', sh_img)

# By-the-minute 24-hour wedding chapel price list (the prompt's signature detail + one tiny joke!)
pr = Image.new('RGB', (512, 512), CREAM)
dp = ImageDraw.Draw(pr)
dp.rectangle((10, 10, 501, 501), outline=GOLD_DK, width=8)
dp.rectangle((22, 22, 489, 489), outline=ROSE_DK, width=3)
dp.text((256, 56), 'WHITE ROSE CHAPEL', font=font(34, 'georgiab'), fill=ROSE_DK, anchor='mm')
dp.text((256, 90), 'OPEN 24 HOURS  -  BY THE MINUTE', font=font(18, 'arialbd'), fill=GOLD_DK, anchor='mm')
dp.line((44, 112, 468, 112), fill=GOLD_DK, width=3)
rates = [
    ('Quick Vows  (5 min)', '$39'),
    ('Silver Package  (10 min)', '$69'),
    ('Gold Package  (15 min)', '$99'),
    ('Each Extra Minute', '$12'),
    ('Staff Witness', '$15'),
    ('Veil or Jacket Rental', '$20'),
    ('Instant Photos  (set of 3)', '$25'),
    ('Auto-Play Organ', 'FREE'),
]
for i, (label, price) in enumerate(rates):
    y = 148 + i * 36
    dp.text((48, y), label, font=font(21, 'arialbd'), fill=INK, anchor='lm')
    dp.text((464, y), price, font=font(21, 'arialbd'), fill=ROSE_DK, anchor='rm')
    dp.line((48, y + 18, 464, y + 18), fill=(214, 200, 180), width=1)
dp.text((256, 456), 'Cash Only  -  No Refunds After "I Do"', font=font(17, 'georgiab'), fill=GOLD_DK, anchor='mm')
PRICE_T = p.texture('qw_prices', pr)

# Open marriage certificate / guestbook ledger
cert = Image.new('RGB', (256, 256), (244, 238, 222))
dc = ImageDraw.Draw(cert)
dc.rectangle((4, 4, 251, 251), outline=GOLD_DK, width=3)
dc.line((128, 6, 128, 249), fill=(186, 174, 152), width=2)
dc.text((66, 30), 'GUESTBOOK', font=font(13, 'georgiab'), fill=ROSE_DK, anchor='mm')
dc.text((190, 30), 'LICENSE', font=font(13, 'georgiab'), fill=ROSE_DK, anchor='mm')
for y in range(60, 232, 22):
    dc.line((16, y, 114, y), fill=(176, 164, 146), width=1)
    dc.line((142, y, 240, y), fill=(176, 164, 146), width=1)
CERT_T = p.texture('qw_cert', cert)

# Office booking calendar (August 1992)
cal = Image.new('RGB', (256, 256), (244, 239, 228))
dca = ImageDraw.Draw(cal)
dca.rectangle((0, 0, 255, 70), fill=ROSE_DK)
dca.text((128, 28), 'WHITE ROSE', font=font(22, 'georgiab'), fill=CREAM, anchor='mm')
dca.text((128, 52), 'AUGUST 1992', font=font(16, 'arialbd'), fill=(246, 224, 158), anchor='mm')
for i, ch in enumerate(('S', 'M', 'T', 'W', 'T', 'F', 'S')):
    dca.text((22 + i * 35, 90), ch, font=font(14, 'arialbd'), fill=ROSE_DK if i in (0, 6) else INK, anchor='mm')
dca.line((10, 102, 246, 102), fill=GOLD_DK, width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 120 + r * 22
        if day in (8, 14, 15, 22, 29):
            dca.ellipse((x - 11, y - 9, x + 11, y + 9), outline=ROSE_DK, width=2)
        dca.text((x, y), str(day), font=font(13, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dca.rectangle((2, 2, 253, 253), outline=GOLD_DK, width=4)
CAL_T = p.texture('qw_calendar', cal)

# Signs
sign_tex('qw_ext_sign', (512, 128), CREAM, [
    (0.38, 'WHITE ROSE CHAPEL', .36, ROSE_DK),
    (0.75, 'OPEN 24 HOURS  -  WALK-INS WELCOME', .17, GOLD_DK),
], border=GOLD_DK, inner=ROSE_DK)
sign_tex('qw_office_sign', (512, 128), CREAM, [
    (0.50, 'OFFICE  -  LICENSES & RENTALS', .30, ROSE_DK),
], border=GOLD_DK, inner=GOLD)
sign_tex('qw_rack_sign', (256, 128), CREAM, [
    (0.35, 'RENTAL VEILS & JACKETS', .18, ROSE_DK),
    (0.70, '$20 EACH  -  $15 DEPOSIT', .17, INK),
], border=GOLD_DK, face='arialbd')
sign_tex('qw_organ_sign', (256, 128), GOLD_DK, [
    (0.38, 'AUTO-PLAY ORGAN', .24, CREAM),
    (0.72, '24 HOURS  -  FREE', .20, (246, 228, 172)),
], border=CREAM, face='arialbd')
sign_tex('qw_hours', (256, 256), CREAM, [
    (0.20, '24 HOURS', .22, ROSE_DK),
    (0.44, 'No Appointment', .12, INK),
    (0.60, 'Needed', .12, INK),
    (0.78, 'License & Rentals', .10, GOLD_DK),
    (0.90, 'In Side Office', .10, GOLD_DK),
], border=GOLD_DK, inner=ROSE_DK, face='arialbd')

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def quad(pts, normal, tex, tile=1.2, colour=(255, 255, 255), light=1.0):
    m.face(pts, normal, tex, colour, tile, light=light)


def flat(x0, y0, x1, y1, z, up, tex, tile=1.2, colour=(255, 255, 255), light=1.0):
    quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), tex, tile, colour, light)


def wall_rect(axis, at, a0, a1, z0, z1, facing, tex=PLASTER_T, tile=1.4, colour=(246, 238, 224), holes=()):
    """Flat full-height plaster wall with optional rectangular holes (u0, u1, h0, h1)."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z0
        for g0, g1 in gaps + [(z1, z1)]:
            hz = min(g0, z1)
            if hz - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                quad([pt(u0, z), pt(u1, z), pt(u1, hz), pt(u0, hz)], normal, tex, tile, colour)
            z = max(z, g1)


def solid_wall(axis, at, a0, a1, z0, z1, out, thick=0.08, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z0
        for g0, g1 in gaps + [(z1, z1)]:
            hz = min(g0, z1)
            if hz - z > 0.005:
                w0, w1 = sorted((at, at + thick * out))
                low, high = ((w0, u0, z), (w1, u1, hz)) if axis == 0 else ((u0, w0, z), (u1, w1, hz))
                m.solid(low, high)
            z = max(z, g1)


def gable_wall(axis, at, y_a, y_b, r_a, r_b, z_eave, z_high, facing, holes=()):
    """Vertical upper gable wall between z_eave and z_high with sloped A-frame shoulders."""
    xs = sorted({y_a, y_b, r_a, r_b, *(v for h in holes for v in h[:2])})
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)

    def top_at(u):
        if u <= r_a:
            return z_eave + (u - y_a) / max(r_a - y_a, 1e-6) * (z_high - z_eave)
        if u >= r_b:
            return z_eave + (y_b - u) / max(y_b - r_b, 1e-6) * (z_high - z_eave)
        return z_high

    pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
    for u0, u1 in zip(xs, xs[1:]):
        if u1 - u0 < 0.005:
            continue
        t0, t1 = top_at(u0), top_at(u1)
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z_cur = z_eave
        for g0, g1 in gaps + [(max(t0, t1), max(t0, t1))]:
            h0, h1 = min(t0, g0), min(t1, g0)
            if max(h0, h1) - z_cur > 0.005:
                if h0 <= z_cur + 0.004:
                    quad([pt(u0, z_cur), pt(u1, z_cur), pt(u1, h1)], normal, PLASTER_T, 1.4, (246, 238, 224))
                elif h1 <= z_cur + 0.004:
                    quad([pt(u0, z_cur), pt(u1, z_cur), pt(u0, h0)], normal, PLASTER_T, 1.4, (246, 238, 224))
                else:
                    quad([pt(u0, z_cur), pt(u1, z_cur), pt(u1, h1), pt(u0, h0)], normal, PLASTER_T, 1.4, (246, 238, 224))
            z_cur = max(z_cur, g1)


# --- Floors (continuous pink plush carpet + berry-rose aisle runner + brass piping) ---
flat(X0, Y0, X1, Y1, F, True, CARPET_T, 1.35)
# Doorway threshold extended all the way to outer facade plane (-13.98) so zero grass shows inside!
flat(-13.98, DOOR_RAW[0], X0, DOOR_RAW[1], F, True, CARPET_T, 1.35)
# Office floor in north wing + passage floor through archway
flat(OFF_X0, OFF_Y0, OFF_X1, OFF_Y1, F, True, CARPET_T, 1.35)
flat(ARCH_X0, Y1, ARCH_X1, OFF_Y0 + 0.04, F, True, CARPET_T, 1.35)
# Solid floor slab under nave, doorway, and office
m.solid((-14.00, Y0, F - 0.12), (X1, Y1 + 0.02, F))
m.solid((OFF_X0, Y1, F - 0.12), (OFF_X1, OFF_Y1 + 0.18, F))

# Deeper rose aisle runner running from the double doors to the altar dais (UV oriented lengthwise!)
RUN_X0, RUN_X1 = -13.42, -4.20
RUN_Y0, RUN_Y1 = YC - 0.78, YC + 0.78
m.face([(RUN_X0, RUN_Y0, F + 0.004), (RUN_X1, RUN_Y0, F + 0.004),
        (RUN_X1, RUN_Y1, F + 0.004), (RUN_X0, RUN_Y1, F + 0.004)],
       (0, 0, 1), RUNNER_T, uv=[(0, 0), (0, 6), (1, 6), (1, 0)])
# Slim gold carpet binding strips along aisle runner edges
m.box((RUN_X0, RUN_Y0 - 0.025, F), (RUN_X1, RUN_Y0 + 0.005, F + 0.009), GOLD_T, (255, 240, 200))
m.box((RUN_X0, RUN_Y1 - 0.005, F), (RUN_X1, RUN_Y1 + 0.025, F + 0.009), GOLD_T, (255, 240, 200))

# --- Main nave vertical walls (single antique-ivory plaster from floor to eave; no hip wainscot recipe!) ---
west_door_hole = [(PDOOR_Y0, PDOOR_Y1, F, DOOR_OPEN_Z)]
west_win_hole = [(W_WIN_Y0, W_WIN_Y1, W_WIN_Z0, W_WIN_Z1)]
north_arch_hole = [(ARCH_X0, ARCH_X1, F, ARCH_Z1)]

wall_rect(0, X0, Y0, Y1, F, EAVE_Z, 1, holes=west_door_hole)
wall_rect(0, X1, Y0, Y1, F, EAVE_Z, -1)
wall_rect(1, Y0, X0, X1, F, EAVE_Z, 1)
wall_rect(1, Y1, X0, X1, F, EAVE_Z, -1, holes=north_arch_hole)

solid_wall(0, X0, Y0, Y1, F, EAVE_Z, -1, holes=west_door_hole)
solid_wall(0, X1, Y0, Y1, F, EAVE_Z, 1)
solid_wall(1, Y0, X0, X1, F, EAVE_Z, -1)
solid_wall(1, Y1, X0, X1, F, EAVE_Z, 1, holes=north_arch_hole)

# --- Main nave gable upper walls (with real west Gothic window opening!) ---
gable_wall(0, X0, Y0, Y1, RIDGE_Y0, RIDGE_Y1, EAVE_Z, HIGH_Z, 1, holes=west_win_hole)
gable_wall(0, X1, Y0, Y1, RIDGE_Y0, RIDGE_Y1, EAVE_Z, HIGH_Z, -1)
solid_wall(0, X0, Y0, Y1, EAVE_Z, HIGH_Z, -1, holes=west_win_hole)
solid_wall(0, X1, Y0, Y1, EAVE_Z, HIGH_Z, 1)

# --- Vaulted A-frame ceiling (cream painted boards with gold ridge ribs!) ---
# South slope
sn_len = math.hypot(RIDGE_Y0 - Y0, HIGH_Z - EAVE_Z)
sn_n = (0, (HIGH_Z - EAVE_Z) / sn_len, -(RIDGE_Y0 - Y0) / sn_len)
quad([(X0, Y0, EAVE_Z), (X1, Y0, EAVE_Z), (X1, RIDGE_Y0, HIGH_Z), (X0, RIDGE_Y0, HIGH_Z)], sn_n, CEIL_T, 1.8, light=1.12)
# North slope
nn_len = math.hypot(Y1 - RIDGE_Y1, HIGH_Z - EAVE_Z)
nn_n = (0, -(HIGH_Z - EAVE_Z) / nn_len, -(Y1 - RIDGE_Y1) / nn_len)
quad([(X0, RIDGE_Y1, HIGH_Z), (X1, RIDGE_Y1, HIGH_Z), (X1, Y1, EAVE_Z), (X0, Y1, EAVE_Z)], nn_n, CEIL_T, 1.8, light=1.12)
# High flat collar ceiling
flat(X0, RIDGE_Y0, X1, RIDGE_Y1, HIGH_Z, False, CEIL_T, 1.8, light=1.18)

# Gold-trimmed white timber A-frame ribs (4 graceful arches along the nave!)
for rx in (-12.85, -9.80, -6.75, -3.70):
    # Side pilasters from floor to eave with gold bases & capitals
    for py in (Y0, Y1 - 0.14):
        m.box((rx - 0.10, py, F), (rx + 0.10, py + 0.14, EAVE_Z), PLASTER_T, (250, 244, 232))
        m.box((rx - 0.12, py - 0.01, F), (rx + 0.12, py + 0.15, F + 0.16), GOLD_T, (255, 240, 200))
        m.box((rx - 0.13, py - 0.01, EAVE_Z - 0.14), (rx + 0.13, py + 0.15, EAVE_Z), GOLD_T, (255, 240, 200))
    # Sloped rafters following the A-frame ceiling with gold soffit strip (safely inside ceiling!)
    m.rod((rx, Y0 + 0.10, EAVE_Z - 0.08), (rx, RIDGE_Y0 + 0.08, HIGH_Z - 0.16), 0.06, PLASTER_T, (248, 240, 224), sides=4)
    m.rod((rx, Y1 - 0.10, EAVE_Z - 0.08), (rx, RIDGE_Y1 - 0.08, HIGH_Z - 0.16), 0.06, PLASTER_T, (248, 240, 224), sides=4)
    m.box((rx - 0.08, RIDGE_Y0 + 0.04, HIGH_Z - 0.18), (rx + 0.08, RIDGE_Y1 - 0.04, HIGH_Z - 0.04), PLASTER_T, (248, 240, 224))
    m.box((rx - 0.055, RIDGE_Y0 + 0.04, HIGH_Z - 0.205), (rx + 0.055, RIDGE_Y1 - 0.04, HIGH_Z - 0.175), GOLD_T, (255, 242, 206))

# Subtle gold skirting and eave crown molding along walls
for z0, z1, tex, col, th in (
    (F, F + 0.10, GOLD_T, (238, 214, 152), 0.02),
    (EAVE_Z - 0.09, EAVE_Z, GOLD_T, (246, 224, 168), 0.03),
):
    m.box((X0, Y0, z0), (X1, Y0 + th, z1), tex, col)
    m.box((X0, Y1 - th, z0), (ARCH_X0, Y1, z1), tex, col)
    m.box((ARCH_X1, Y1 - th, z0), (X1, Y1, z1), tex, col)
    m.box((X1 - th, Y0, z0), (X1, Y1, z1), tex, col)
    m.box((X0, Y0, z0), (X0 + th, DOOR_RAW[0], z1), tex, col)
    m.box((X0, DOOR_RAW[1], z0), (X0 + th, Y1, z1), tex, col)

# --- Tiny North Wing Office walls & vaulted ceiling ---
off_north_win = [(N_WIN_X0, N_WIN_X1, N_WIN_Z0, N_WIN_Z1)]
wall_rect(1, OFF_Y0, OFF_X0, OFF_X1, F, OFF_EAVE_Z, 1, holes=north_arch_hole)
wall_rect(1, OFF_Y1, OFF_X0, OFF_X1, F, OFF_EAVE_Z, -1, holes=off_north_win)
wall_rect(0, OFF_X0, OFF_Y0, OFF_Y1, F, OFF_EAVE_Z, 1)
wall_rect(0, OFF_X1, OFF_Y0, OFF_Y1, F, OFF_EAVE_Z, -1)

solid_wall(1, OFF_Y0, OFF_X0, OFF_X1, F, OFF_EAVE_Z, -1, holes=north_arch_hole)
solid_wall(1, OFF_Y1, OFF_X0, OFF_X1, F, OFF_EAVE_Z, 1, holes=off_north_win)
solid_wall(0, OFF_X0, OFF_Y0, OFF_Y1, F, OFF_EAVE_Z, -1)
solid_wall(0, OFF_X1, OFF_Y0, OFF_Y1, F, OFF_EAVE_Z, 1)

# Upper gable walls for office (axis 1 = north/south)
gable_wall(1, OFF_Y0, OFF_X0, OFF_X1, OFF_RX0, OFF_RX1, OFF_EAVE_Z, OFF_HIGH_Z, 1)
gable_wall(1, OFF_Y1, OFF_X0, OFF_X1, OFF_RX0, OFF_RX1, OFF_EAVE_Z, OFF_HIGH_Z, -1, holes=off_north_win)
solid_wall(1, OFF_Y0, OFF_X0, OFF_X1, OFF_EAVE_Z, OFF_HIGH_Z, -1)
solid_wall(1, OFF_Y1, OFF_X0, OFF_X1, OFF_EAVE_Z, OFF_HIGH_Z, 1, holes=off_north_win)

# Office sloped ceiling (west & east slopes + flat collar strip)
ow_len = math.hypot(OFF_RX0 - OFF_X0, OFF_HIGH_Z - OFF_EAVE_Z)
quad([(OFF_X0, OFF_Y0, OFF_EAVE_Z), (OFF_RX0, OFF_Y0, OFF_HIGH_Z), (OFF_RX0, OFF_Y1, OFF_HIGH_Z), (OFF_X0, OFF_Y1, OFF_EAVE_Z)],
     ((OFF_HIGH_Z - OFF_EAVE_Z) / ow_len, 0, -(OFF_RX0 - OFF_X0) / ow_len), CEIL_T, 1.5, light=1.12)
oe_len = math.hypot(OFF_X1 - OFF_RX1, OFF_HIGH_Z - OFF_EAVE_Z)
quad([(OFF_RX1, OFF_Y0, OFF_HIGH_Z), (OFF_X1, OFF_Y0, OFF_EAVE_Z), (OFF_X1, OFF_Y1, OFF_EAVE_Z), (OFF_RX1, OFF_Y1, OFF_HIGH_Z)],
     (-(OFF_HIGH_Z - OFF_EAVE_Z) / oe_len, 0, -(OFF_X1 - OFF_RX1) / oe_len), CEIL_T, 1.5, light=1.12)
flat(OFF_RX0, OFF_Y0, OFF_RX1, OFF_Y1, OFF_HIGH_Z, False, CEIL_T, 1.5, light=1.16)

# Office doorway casing (white & gold trim around archway x = -9.96..-8.52, y = 1.56..1.74)
m.box((ARCH_X0 - 0.12, Y1 - 0.04, F), (ARCH_X0, Y1 + 0.22, ARCH_Z1 + 0.10), PLASTER_T, (250, 244, 232))
m.box((ARCH_X1, Y1 - 0.04, F), (ARCH_X1 + 0.12, Y1 + 0.22, ARCH_Z1 + 0.10), PLASTER_T, (250, 244, 232))
m.box((ARCH_X0 - 0.14, Y1 - 0.05, ARCH_Z1), (ARCH_X1 + 0.14, Y1 + 0.23, ARCH_Z1 + 0.14), GOLD_T, (255, 240, 200))
# Doorway reveal ceiling inside wall thickness (keep solid clear!)
flat(ARCH_X0, Y1, ARCH_X1, OFF_Y0 + 0.02, ARCH_Z1, False, PLASTER_T, 1.0)
# West doorway side panels & transom filling exact difference between DOOR_RAW (3.00 x 2.65) and portal double doors (1.90 x 2.10)
# Inset 2 cm from outer plane (-13.945) and 2 cm below soffit (-6.344) so zero z-fighting with wddngchpl02_lvs!
m.box((-13.90, DOOR_RAW[0] + 0.02, F), (X0 - 0.02, PDOOR_Y0 + 0.02, DOOR_RAW[2] - 0.02), PLASTER_T, (246, 238, 224), solid=True)
m.box((-13.90, PDOOR_Y1 - 0.02, F), (X0 - 0.02, DOOR_RAW[1] - 0.02, DOOR_RAW[2] - 0.02), PLASTER_T, (246, 238, 224), solid=True)
m.box((-13.90, PDOOR_Y0, DOOR_OPEN_Z - 0.02), (X0 - 0.02, PDOOR_Y1, DOOR_RAW[2] - 0.02), PLASTER_T, (246, 238, 224), solid=True)
# Subtle gold trim framing the exterior side panels and interior archway
m.box((-13.92, PDOOR_Y0 - 0.05, F), (-13.89, PDOOR_Y0 + 0.03, DOOR_OPEN_Z + 0.05), GOLD_T, (246, 220, 152))
m.box((-13.92, PDOOR_Y1 - 0.03, F), (-13.89, PDOOR_Y1 + 0.05, DOOR_OPEN_Z + 0.05), GOLD_T, (246, 220, 152))
m.box((-13.92, PDOOR_Y0 - 0.05, DOOR_OPEN_Z - 0.03), (-13.89, PDOOR_Y1 + 0.05, DOOR_OPEN_Z + 0.06), GOLD_T, (246, 220, 152))
m.box((X0, PDOOR_Y0 - 0.08, F), (X0 + 0.04, PDOOR_Y0 + 0.02, DOOR_OPEN_Z + 0.08), GOLD_T, (252, 236, 194))
m.box((X0, PDOOR_Y1 - 0.02, F), (X0 + 0.04, PDOOR_Y1 + 0.08, DOOR_OPEN_Z + 0.08), GOLD_T, (252, 236, 194))
m.box((X0, PDOOR_Y0 - 0.08, DOOR_OPEN_Z), (X0 + 0.04, PDOOR_Y1 + 0.08, DOOR_OPEN_Z + 0.08), GOLD_T, (252, 236, 194))
# West Gothic window solid reveal tunnel (inset 3 cm inside outer wall plane x=-14.078 -> zero z-fight!)
m.box((-14.04, W_WIN_Y0 - 0.05, W_WIN_Z0 - 0.05), (X0, W_WIN_Y1 + 0.05, W_WIN_Z0 + 0.01), PLASTER_T, (248, 240, 226))
m.box((-14.04, W_WIN_Y0 - 0.05, W_WIN_Z1 - 0.01), (X0, W_WIN_Y1 + 0.05, W_WIN_Z1 + 0.05), PLASTER_T, (248, 240, 226))
m.box((-14.04, W_WIN_Y0 - 0.05, W_WIN_Z0), (X0, W_WIN_Y0 + 0.01, W_WIN_Z1), PLASTER_T, (248, 240, 226))
m.box((-14.04, W_WIN_Y1 - 0.01, W_WIN_Z0), (X0, W_WIN_Y1 + 0.05, W_WIN_Z1), PLASTER_T, (248, 240, 226))
# North office Gothic window solid reveal tunnel (inset 2 cm inside outer wall plane y=6.953 -> zero z-fight!)
m.box((N_WIN_X0 - 0.05, OFF_Y1, N_WIN_Z0 - 0.05), (N_WIN_X1 + 0.05, 6.93, N_WIN_Z0 + 0.01), PLASTER_T, (248, 240, 226))
m.box((N_WIN_X0 - 0.05, OFF_Y1, N_WIN_Z1 - 0.01), (N_WIN_X1 + 0.05, 6.93, N_WIN_Z1 + 0.05), PLASTER_T, (248, 240, 226))
m.box((N_WIN_X0 - 0.05, OFF_Y1, N_WIN_Z0), (N_WIN_X0 + 0.01, 6.93, N_WIN_Z1), PLASTER_T, (248, 240, 226))
m.box((N_WIN_X1 - 0.01, OFF_Y1, N_WIN_Z0), (N_WIN_X1 + 0.05, 6.93, N_WIN_Z1), PLASTER_T, (248, 240, 226))
# Office gold skirting
m.box((OFF_X0, OFF_Y0, F), (OFF_X0 + 0.02, OFF_Y1, F + 0.10), GOLD_T, (238, 214, 152))
m.box((OFF_X1 - 0.02, OFF_Y0, F), (OFF_X1, OFF_Y1, F + 0.10), GOLD_T, (238, 214, 152))
m.box((OFF_X0, OFF_Y1 - 0.02, F), (OFF_X1, OFF_Y1, F + 0.10), GOLD_T, (238, 214, 152))

# Make the room shell
m.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
wf = sets.Set(p, 'window frames', (0, 0, 0), 270, 0)
wg = sets.Set(p, 'window glass', (0, 0, 0), 270, 0)


def gothic_window(axis, a0, a1, z0, z1, pane_at, inner, normal, mullions=2):
    def bar(u0, u1, w0, w1, deep=0.04, col=(244, 236, 222), tex=PLASTER_T):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = pane_at - deep, pane_at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        wf.mesh.box(low, high, tex, col)
    bar(a0, a1, z0, z0 + 0.06, 0.06, (250, 244, 230))
    bar(a0, a1, z1 - 0.06, z1, 0.06, (250, 244, 230))
    bar(a0, a0 + 0.06, z0, z1, 0.06, (250, 244, 230))
    bar(a1 - 0.06, a1, z0, z1, 0.06, (250, 244, 230))
    for k in range(1, mullions + 1):
        u = a0 + (a1 - a0) * k / (mullions + 1)
        bar(u - 0.028, u + 0.028, z0, z1, 0.045, (238, 216, 156), GOLD_T)
    bar(a0, a1, z0 + (z1 - z0) * 0.62, z0 + (z1 - z0) * 0.62 + 0.04, 0.035, (238, 216, 156), GOLD_T)
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    wg.mesh.face([pt(a0 + 0.04, z0 + 0.04), pt(a1 - 0.04, z0 + 0.04), pt(a1 - 0.04, z1 - 0.04), pt(a0 + 0.04, z1 - 0.04)],
                 normal, 'a51_glass', (244, 228, 222), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    wg.mesh.solid(low, high)
    # Interior window sill
    low, high = [0, 0, z0 - 0.05], [0, 0, z0 + 0.01]
    low[axis], high[axis] = sorted((inner, inner + (0.07 if axis == 0 else -0.07)))
    low[1 - axis], high[1 - axis] = a0 - 0.06, a1 + 0.06
    wf.mesh.box(low, high, GOLD_T, (252, 236, 194))


# Offset glass slightly inward from exterior plane so it never z-fights wddngchpl02_lvs
gothic_window(0, W_WIN_Y0, W_WIN_Y1, W_WIN_Z0, W_WIN_Z1, -13.94, X0, (1, 0, 0))
gothic_window(1, N_WIN_X0, N_WIN_X1, N_WIN_Z0, N_WIN_Z1, 6.86, OFF_Y1, (0, -1, 0))

# Sheer ivory side drapes + valance framing the north office window
for dx in (N_WIN_X0 - 0.04, N_WIN_X1 - 0.24):
    wf.mesh.box((dx, OFF_Y1 - 0.13, N_WIN_Z0 - 0.18), (dx + 0.28, OFF_Y1 - 0.04, N_WIN_Z1 + 0.06), CURT_T, (250, 240, 228))
wf.mesh.box((N_WIN_X0 - 0.06, OFF_Y1 - 0.14, N_WIN_Z1 - 0.14), (N_WIN_X1 + 0.06, OFF_Y1 - 0.04, N_WIN_Z1 + 0.06), CURT_T, (246, 232, 224))
wf.mesh.rod((N_WIN_X0 - 0.18, OFF_Y1 - 0.10, N_WIN_Z1 + 0.08), (N_WIN_X1 + 0.18, OFF_Y1 - 0.10, N_WIN_Z1 + 0.08), 0.02, GOLD_T, (240, 210, 128), sides=6)

wf.mesh.make()
wg.mesh.make(glass=True)

# Real swinging clear-glass & brass double doors (portal 0.95 x 2.10 m each -> clear 24 cm under canopy!)
west_door_s = p.door('portal', (-13.78, PDOOR_Y0, F), 90)
west_door_n = p.door('portal', (-13.78, PDOOR_Y1, F), 270)

# Exterior chapel sign mounted proud of the west gable wall (x = -14.11 clears the -13.95 facade & window trim!)
_sw, _sh, _sd = 2.60, 0.56, 0.04
_sv = np.array([
    [-_sd, -_sw / 2, 2.98], [-_sd, _sw / 2, 2.98], [-_sd, _sw / 2, 2.98 + _sh], [-_sd, -_sw / 2, 2.98 + _sh],
    [0.14, -_sw / 2, 2.98], [0.14, _sw / 2, 2.98], [0.14, _sw / 2, 2.98 + _sh], [0.14, -_sw / 2, 2.98 + _sh],
], float)
_st = np.array([[0, 3, 2], [0, 2, 1], [4, 5, 6], [4, 6, 7], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[1, 1], [0, 1], [0, 0], [1, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[-1, 0, 0]] * 4 + [[1, 0, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('qw_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(GOLD_T, (218, 184, 102, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (-14.12, YC, F))

# ---------------------------------------------------------------------------------------------------- cut wddngchpl02_lvs
# Remove only the west front doors, west Gothic window, north office Gothic window, and the interior space we claim.
vis_holes = [
    ((-13.70, DOOR_RAW[0], GROUND_Z - 0.02), (X0 + 0.01, DOOR_RAW[1], DOOR_RAW[2] + 0.01)),
    ((-14.20, W_WIN_Y0, W_WIN_Z0), (-13.45, W_WIN_Y1, W_WIN_Z1)),
    ((N_WIN_X0, OFF_Y1 - 0.05, N_WIN_Z0), (N_WIN_X1, 7.10, N_WIN_Z1)),
]
# Cut the north wall of the main nave ONLY at the archway into the office wing (leaving outer facade intact!)
vis_holes.append(((ARCH_X0, Y1 - 0.05, GROUND_Z - 0.02), (ARCH_X1, OFF_Y0 + 0.25, ARCH_Z1)))

col_holes = [
    ((-14.08, DOOR_RAW[0] - 0.12, GROUND_Z - 0.05), (X0 + 0.01, DOOR_RAW[1] + 0.12, DOOR_RAW[2] + 0.04)),
    ((-14.25, W_WIN_Y0, W_WIN_Z0), (-13.45, W_WIN_Y1, W_WIN_Z1)),
    ((N_WIN_X0, OFF_Y1 - 0.05, N_WIN_Z0), (N_WIN_X1, 7.20, N_WIN_Z1)),
    ((ARCH_X0, Y1 - 0.05, GROUND_Z - 0.05), (ARCH_X1, OFF_Y0 + 0.30, ARCH_Z1)),
]

NAVE_CUT = ((X0 - 0.04, Y0 - 0.04, GROUND_Z + 0.02), (X1 + 0.04, Y1 + 0.04, HIGH_Z - 0.05))
OFF_CUT = ((OFF_X0 - 0.04, OFF_Y0 - 0.02, GROUND_Z + 0.02), (OFF_X1 + 0.04, OFF_Y1 + 0.04, OFF_HIGH_Z - 0.05))

parts = []
for q in B.parts:
    q = cut.part(q, *NAVE_CUT, **p.in_building(B))
    q = cut.part(q, *OFF_CUT, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Clean jamb frames on the building model for the cut window openings
parts.append(cut.frame((-14.078, W_WIN_Y0, W_WIN_Z0), (-13.945, W_WIN_Y1, W_WIN_Z1), 0, 'vgschapelwall02_128', uv=0.5))
parts.append(cut.frame((N_WIN_X0, 6.883, N_WIN_Z0), (N_WIN_X1, 6.953, N_WIN_Z1), 1, 'vgschapelwall02_128', uv=0.5))

solid = cut.collision(B.collision, *NAVE_CUT, **p.in_building(B))
solid = cut.collision(solid, *OFF_CUT, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- chapel furniture & centerpieces
def silk_bouquet(mesh, cx, cy, z, scale=1.0, seed=0):
    """Lush compact dusty-pink, ivory, and deep-rose silk flower cluster (lean city triangle budget)."""
    rng = np.random.RandomState(seed)
    leaf_cols = ((84, 118, 76), (96, 126, 84))
    petal_cols = ((246, 236, 224), (218, 134, 148), (178, 72, 92))
    for k in range(3):
        ang = k * 2 * math.pi / 3 + rng.uniform(-0.2, 0.2)
        r = 0.095 * scale
        dx, dy = r * math.cos(ang), r * math.sin(ang)
        mesh.box((cx + dx - 0.05 * scale, cy + dy - 0.05 * scale, z + 0.01),
                 (cx + dx + 0.05 * scale, cy + dy + 0.05 * scale, z + 0.045 * scale),
                 PLASTER_T, leaf_cols[k % 2], skip='z')
    for k in range(4):
        ang = k * 2 * math.pi / 3 + rng.uniform(-0.15, 0.15)
        r = (0.0 if k == 0 else 0.08 * scale)
        dz = (0.085 if k == 0 else 0.04) * scale
        sz = (0.070 if k == 0 else 0.058) * scale
        dx, dy = r * math.cos(ang), r * math.sin(ang)
        mesh.box((cx + dx - sz * 0.72, cy + dy - sz * 0.72, z + dz),
                 (cx + dx + sz * 0.72, cy + dy + sz * 0.72, z + dz + sz),
                 PLASTER_T, petal_cols[k % 3])


def flower_urn(cx, cy, z=F, tall=0.92, seed=0):
    """White-and-gold pedestal topped with a fluted gold urn and silk rose arrangement."""
    s = sets.Set(p, 'flower urn %d' % seed, (cx, cy, z), 270, seed)
    um = s.mesh
    um.box((-0.20, -0.20, 0.0), (0.20, 0.20, 0.06), GOLD_T, (240, 212, 146))
    um.box((-0.15, -0.15, 0.06), (0.15, 0.15, tall), PLASTER_T, (248, 240, 226))
    um.box((-0.19, -0.19, tall), (0.19, 0.19, tall + 0.05), GOLD_T, (246, 220, 158))
    um.rod((0, 0, tall + 0.05), (0, 0, tall + 0.14), 0.10, GOLD_T, (240, 210, 134), sides=6, end_radius=0.06)
    um.rod((0, 0, tall + 0.14), (0, 0, tall + 0.34), 0.07, GOLD_T, (246, 218, 148), sides=6, end_radius=0.16)
    um.rod((0, 0, tall + 0.34), (0, 0, tall + 0.38), 0.16, GOLD_T, (252, 228, 162), sides=6, end_radius=0.18)
    silk_bouquet(um, 0, 0, tall + 0.37, scale=1.28, seed=seed)
    um.solid((-0.20, -0.20, 0), (0.20, 0.20, tall + 0.38))
    s.occupies((-0.20, -0.20, 0), (0.20, 0.20, tall + 0.65))
    um.make()


def white_chair(cx, cy, facing_deg=0, seed=0):
    """Real-size 1992 Las Venturas white-and-gold wedding chair with rose cushion (front toward facing_deg)."""
    s = sets.Set(p, 'chair %d' % seed, (cx, cy, F), facing_deg, seed)
    cm = s.mesh
    # Set local: front is -y (at facing_deg=0 -> faces +x EAST!)
    W, D, SH, BH = 0.21, 0.20, 0.45, 0.90
    WHITE = (248, 242, 232)
    for lx in (-W + 0.025, W - 0.025):
        for ly in (-D + 0.025, D - 0.025):
            cm.box((lx - 0.02, ly - 0.02, 0.0), (lx + 0.02, ly + 0.02, SH - 0.03), PLASTER_T, WHITE, skip='z')
    cm.box((-W, -D, SH - 0.045), (W, D, SH - 0.005), PLASTER_T, WHITE)
    cm.box((-W + 0.015, -D + 0.01, SH - 0.005), (W - 0.015, D - 0.03, SH + 0.035), CARPET_T, (226, 178, 186), skip='z')
    for lx in (-W + 0.025, W - 0.025):
        cm.box((lx - 0.02, D - 0.045, SH - 0.02), (lx + 0.02, D - 0.005, BH), PLASTER_T, WHITE, skip='z')
        cm.box((lx - 0.026, D - 0.051, BH), (lx + 0.026, D + 0.001, BH + 0.045), GOLD_T, (252, 224, 152), skip='z')
    cm.box((-W + 0.02, D - 0.042, BH - 0.065), (W - 0.02, D - 0.008, BH - 0.015), PLASTER_T, WHITE, skip='xX')
    cm.box((-W + 0.02, D - 0.042, SH + 0.14), (W - 0.02, D - 0.008, SH + 0.175), GOLD_T, (242, 212, 144), skip='xX')
    for sx in (-0.065, 0.065):
        cm.box((sx - 0.016, D - 0.036, SH + 0.175), (sx + 0.016, D - 0.014, BH - 0.065), PLASTER_T, WHITE, skip='zZ')
    # Full collision including backrest so people cannot walk through chairs
    cm.solid((-W, -D, 0), (W, D, SH + 0.04))
    cm.solid((-W, D - 0.05, SH), (W, D + 0.01, BH + 0.04))
    s.occupies((-W - 0.02, -D - 0.02, 0), (W + 0.02, D + 0.02, BH + 0.06))
    cm.make()


# ---------------------------------------------------------------------------------------------------- altar dais, curtains & heart-shaped arch
altar = sets.Set(p, 'altar and heart arch', (X1, YC, F), 180, 10)
am = altar.mesh
# Set frame at (X1, YC, F), facing=180 -> Set local -y is WEST (into the nave), +y is EAST (into the wall),
# local +x is SOUTH, local -x is NORTH.

# Draped ivory-cream satin backdrop curtains along the east wall (strictly inside X1!)
am.box((-2.85, -0.06, 0.0), (2.85, -0.01, 4.35), CURT_T, (250, 240, 224))
# Gold pleated valance across top of curtains + draped rose side swags
am.box((-2.95, -0.16, 4.05), (2.95, -0.01, 4.38), GOLD_T, (248, 222, 158))
for side in (-1, 1):
    am.box((side * 2.55 - 0.35, -0.15, 0.28), (side * 2.55 + 0.35, -0.04, 4.05), CURT_T, (238, 198, 204))
    am.box((side * 2.55 - 0.38, -0.18, 1.55), (side * 2.55 + 0.38, -0.03, 1.66), GOLD_T, (252, 224, 150))

# Two-step carpeted altar dais (14 cm per step, brass nosing!)
am.box((-3.05, -2.50, 0.0), (3.05, 0.0, 0.14), CARPET_T, (182, 120, 130))
am.box((-3.06, -2.52, 0.125), (3.06, -2.49, 0.145), GOLD_T, (252, 226, 156))
am.box((-3.07, -2.52, 0.125), (-3.04, 0.0, 0.145), GOLD_T, (252, 226, 156))
am.box((3.04, -2.52, 0.125), (3.07, 0.0, 0.145), GOLD_T, (252, 226, 156))

am.box((-2.35, -1.85, 0.14), (2.35, 0.0, 0.28), CARPET_T, (166, 86, 98))
am.box((-2.36, -1.87, 0.265), (2.36, -1.84, 0.285), GOLD_T, (252, 226, 156))
am.box((-2.37, -1.87, 0.265), (-2.34, 0.0, 0.285), GOLD_T, (252, 226, 156))
am.box((2.34, -1.87, 0.265), (2.37, 0.0, 0.285), GOLD_T, (252, 226, 156))

am.solid((-3.05, -2.50, 0.0), (3.05, 0.0, 0.14))
am.solid((-2.35, -1.85, 0.14), (2.35, 0.0, 0.28))

# HEART-SHAPED ARCH WITH LITTLE BULBS (centered on upper dais at local y = -0.68, base z = 0.28!)
AY = -0.68
AZ = 0.28
# Two crisp white-and-gold supporting columns meeting the heart arch curves seamlessly!
for side in (-1, 1):
    px = side * 0.92
    am.box((px - 0.14, AY - 0.14, AZ), (px + 0.14, AY + 0.14, AZ + 0.12), GOLD_T, (248, 222, 158))
    am.box((px - 0.09, AY - 0.09, AZ + 0.12), (px + 0.09, AY + 0.09, AZ + 1.48), PLASTER_T, (252, 246, 236))
    am.box((px - 0.13, AY - 0.13, AZ + 1.40), (px + 0.13, AY + 0.13, AZ + 1.50), GOLD_T, (248, 222, 158))
    silk_bouquet(am, px - side * 0.04, AY - 0.12, AZ + 0.12, scale=0.88, seed=30 + side)

# Parametric heart curve for the upper arch (width ~3.10 m, peak at z = AZ + 3.05 m!)
def heart_pt(t, scale=0.096, z_off=2.12):
    hx = 16.0 * (math.sin(t) ** 3) * scale
    hz = (13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t)) * scale + z_off
    return hx, AZ + hz

# Double-ring white lattice heart arch + inner gold ring (24 smooth segments, low-poly!)
N_SEG = 24
pts_outer = [heart_pt(2 * math.pi * i / N_SEG, scale=0.100, z_off=2.12) for i in range(N_SEG)]
pts_inner = [heart_pt(2 * math.pi * i / N_SEG, scale=0.088, z_off=2.12) for i in range(N_SEG)]
for i in range(N_SEG):
    p0, p1 = pts_outer[i], pts_outer[(i + 1) % N_SEG]
    q0, q1 = pts_inner[i], pts_inner[(i + 1) % N_SEG]
    if p0[1] < AZ + 1.15 and p1[1] < AZ + 1.15:
        continue
    am.rod((p0[0], AY, p0[1]), (p1[0], AY, p1[1]), 0.055, PLASTER_T, (254, 248, 240), sides=5)
    am.rod((q0[0], AY, q0[1]), (q1[0], AY, q1[1]), 0.032, GOLD_T, (252, 224, 148), sides=4)
    if i % 2 == 0:
        am.rod((p0[0], AY, p0[1]), (q0[0], AY, q0[1]), 0.018, GOLD_T, (244, 212, 138), sides=4)

# Smooth struts tying the heart arch lower cheeks directly into the two column capitals
for side in (-1, 1):
    am.rod((side * 0.92, AY, AZ + 1.44), (side * 1.18, AY, AZ + 1.62), 0.055, PLASTER_T, (254, 248, 240), sides=5)

# Glowing little warm-amber marquee bulbs traced evenly around the heart!
for i in range(N_SEG):
    bx, bz = heart_pt(2 * math.pi * i / N_SEG, scale=0.094, z_off=2.12)
    if bz < AZ + 1.18:
        continue
    am.box((bx - 0.034, AY - 0.115, bz - 0.034), (bx + 0.034, AY - 0.055, bz + 0.034), PLASTER_T, (255, 236, 172), light=1.9)
    am.box((bx - 0.020, AY - 0.055, bz - 0.020), (bx + 0.020, AY - 0.035, bz + 0.020), GOLD_T, (220, 182, 92))

# Lush silk rose clusters at top cleft and both upper lobes of the heart arch
for t_ang, sd in ((0.0, 41), (0.85, 42), (-0.85, 43)):
    fx, fz = heart_pt(t_ang, scale=0.100, z_off=2.12)
    silk_bouquet(am, fx, AY - 0.09, fz - 0.06, scale=0.90, seed=sd)

# Minister's white-and-gold lectern on the north-front side of the upper dais
LX, LY = -1.35, -1.55
am.box((LX - 0.30, LY - 0.22, 0.28), (LX + 0.30, LY + 0.22, 0.34), GOLD_T, (248, 222, 156))
am.box((LX - 0.22, LY - 0.16, 0.34), (LX + 0.22, LY + 0.16, 1.32), PLASTER_T, (250, 244, 234))
am.box((LX - 0.34, LY - 0.26, 1.32), (LX + 0.34, LY + 0.24, 1.38), GOLD_T, (248, 222, 156))
# Slanted reading top & open binder
am.box((LX - 0.24, LY - 0.14, 1.38), (LX + 0.24, LY + 0.12, 1.40), PLASTER_T, (255, 255, 255),
       faces={'z': dict(texture=CERT_T, colour=(255, 255, 255), fit=True)})
am.solid((LX - 0.30, LY - 0.22, 0.28), (LX + 0.30, LY + 0.22, 1.38))

am.solid((-1.06, AY - 0.14, AZ), (-0.78, AY + 0.14, AZ + 1.50))
am.solid((0.78, AY - 0.14, AZ), (1.06, AY + 0.14, AZ + 1.50))
# Solid collision under heart arch up to waist/arch level so people cannot walk through the heart lattice
am.solid((-0.80, AY - 0.08, AZ), (0.80, AY + 0.08, AZ + 1.50))
am.make()

# Two grand flanking silk flower urns just off the altar dais corners
flower_urn(-4.48, -5.85, F, tall=0.95, seed=11)
flower_urn(-4.48, 0.35, F, tall=0.95, seed=12)

# ---------------------------------------------------------------------------------------------------- self-playing organ (south-east corner!)
# Placed neatly beside the altar dais at x = -2.85, y = -6.45, facing north (+y) toward the chapel / altar!
# Set local at (-2.85, -6.50, F), facing=90 -> Set local -y faces +y (NORTH, toward chapel), +y is SOUTH wall.
org = sets.Set(p, 'self playing organ', (-2.95, -7.06, F), 90, 50)
om = org.mesh
# Ivory-and-gold organ console cabinet (1.42 m wide, 0.62 m deep, 1.24 m tall + brass pipes up to 2.72 m!)
om.box((-0.72, -0.58, 0.0), (0.72, -0.02, 0.80), PLASTER_T, (242, 232, 212))
om.box((-0.74, -0.60, 0.0), (0.74, -0.02, 0.10), GOLD_T, (226, 192, 112))
# Decorative gold panel molding on sides and front
om.box((-0.66, -0.60, 0.16), (0.66, -0.57, 0.72), GOLD_T, (238, 208, 134))
# Foot pedalboard sticking slightly toward chapel (-y)
om.box((-0.52, -0.78, 0.02), (0.52, -0.58, 0.08), WOOD_T, (158, 120, 82))
for px in np.linspace(-0.44, 0.44, 11):
    om.box((px - 0.022, -0.76, 0.08), (px + 0.022, -0.58, 0.11), WOOD_T, (226, 202, 162))
# Upper console + dual stacked keyboards (keys texture strictly on TOP face!)
om.box((-0.76, -0.64, 0.80), (0.76, -0.02, 0.94), WOOD_T, (206, 168, 120))
om.box((-0.60, -0.62, 0.94), (0.60, -0.36, 0.99), PLASTER_T, (246, 240, 228),
       faces={'Z': dict(texture=KEYS_T, colour=(255, 255, 255), fit=True)})
om.box((-0.60, -0.44, 0.99), (0.60, -0.22, 1.05), PLASTER_T, (246, 240, 228),
       faces={'Z': dict(texture=KEYS_T, colour=(255, 255, 255), fit=True)})
# Stop tabs flanking the keyboards
for sx in (-0.68, 0.68):
    om.box((sx - 0.05, -0.46, 0.94), (sx + 0.05, -0.24, 1.06), GOLD_T, (240, 212, 142))
# Auto-play player-roll window with perforated paper music roll!
om.box((-0.44, -0.32, 1.06), (0.44, -0.02, 1.38), PLASTER_T, (248, 240, 224))
om.box((-0.34, -0.335, 1.12), (0.34, -0.315, 1.32), ROLL_T, (255, 255, 255), fit=True)
om.rod((-0.34, -0.345, 1.29), (0.34, -0.345, 1.29), 0.026, WOOD_T, (186, 146, 98), sides=8)
om.rod((-0.34, -0.345, 1.14), (0.34, -0.345, 1.14), 0.026, WOOD_T, (186, 146, 98), sides=8)
# Brass plaque "AUTO-PLAY ORGAN - 24 HOURS"
om.box((-0.26, -0.605, 0.56), (0.26, -0.585, 0.74), GOLD_T, (255, 255, 255),
       faces={'y': dict(texture='qw_organ_sign', colour=(255, 255, 255), fit=True)})
# Music desk with "BRIDAL MARCH" sheet music
om.box((-0.32, -0.28, 1.38), (0.32, -0.24, 1.66), WOOD_T, (176, 134, 92))
om.box((-0.24, -0.29, 1.41), (0.24, -0.275, 1.64), SHEET_T, (255, 255, 255), fit=True)
# Brass organ pipe rack rising symmetrically behind console!
om.box((-0.74, -0.20, 1.38), (0.74, -0.02, 1.48), GOLD_T, (242, 212, 138))
pipe_xs = np.linspace(-0.62, 0.62, 11)
for i, px in enumerate(pipe_xs):
    dist = abs(i - 5)
    top_z = 2.46 - dist * 0.14
    rad = 0.044 - dist * 0.003
    om.rod((px, -0.10, 1.48), (px, -0.10, top_z), rad, GOLD_T, (252, 224, 148), sides=6)
    om.rod((px, -0.10, top_z), (px, -0.10, top_z + 0.06), rad, GOLD_T, (206, 168, 92), sides=6, end_radius=rad * 0.45)
# Empty padded organ bench pulled neatly slightly clear in front (keys face north +y -> bench sits at y = -6.00)
om.box((-0.44, -1.26, 0.44), (0.44, -0.92, 0.49), PLASTER_T, (248, 240, 226))
om.box((-0.42, -1.24, 0.49), (0.42, -0.94, 0.54), CARPET_T, (226, 178, 186))
for bx in (-0.38, 0.34):
    for by in (-1.20, -0.98):
        om.box((bx, by, 0.0), (bx + 0.045, by + 0.045, 0.44), PLASTER_T, (248, 240, 226))
om.solid((-0.76, -0.64, 0.0), (0.76, 0.0, 1.48))
om.solid((-0.44, -1.26, 0.0), (0.44, -0.92, 0.54))
org.occupies((-0.78, -1.28, 0.0), (0.78, 0.0, 2.55))
om.make()

# ---------------------------------------------------------------------------------------------------- rows of white wedding chairs
# 3 rows x 3 chairs on NORTH side (east of office doorway!) and 4 rows x 3 chairs on SOUTH side = 21 white chairs!
# All chairs face EAST (+x -> facing_deg = 0 since local -y points east when facing=0!)
chair_seed = 100
for rx in (-7.65, -6.55, -5.45):
    for cy in (-1.12, -0.48, 0.16):
        white_chair(rx, cy, facing_deg=0, seed=chair_seed)
        chair_seed += 1
for rx in (-8.75, -7.65, -6.55, -5.45):
    for cy in (-4.40, -5.04, -5.68):
        white_chair(rx, cy, facing_deg=0, seed=chair_seed)
        chair_seed += 1

# Silk floral aisle markers (slim white-and-gold stanchions lining the center aisle!)
for mx in (-8.75, -6.55, -5.45):
    for my in (-3.92, -1.60):
        if mx == -8.75 and my == -1.60:
            continue  # keep office doorway approach completely wide open!
        st = sets.Set(p, 'aisle marker %.1f %.1f' % (mx, my), (mx, my, F), 270, int(abs(mx * 10 + my)))
        st.mesh.rod((0, 0, 0.0), (0, 0, 0.04), 0.11, GOLD_T, (242, 212, 138), sides=6)
        st.mesh.rod((0, 0, 0.04), (0, 0, 0.78), 0.022, GOLD_T, (250, 224, 152), sides=5)
        silk_bouquet(st.mesh, 0, 0, 0.78, scale=0.64, seed=int(abs(mx * 7 + my * 13)))
        st.mesh.solid((-0.11, -0.11, 0), (0.11, 0.11, 0.85))
        st.occupies((-0.12, -0.12, 0), (0.12, 0.12, 1.05))
        st.mesh.make()

# ---------------------------------------------------------------------------------------------------- vestibule & waiting nook
# Guestbook stand inside south-west vestibule (facing center aisle)
gb = sets.Set(p, 'guestbook stand', (-11.75, -5.25, F), 90, 70)
gbm = gb.mesh
gbm.box((-0.24, -0.18, 0.0), (0.24, 0.18, 0.06), GOLD_T, (240, 212, 146))
gbm.box((-0.12, -0.12, 0.06), (0.12, 0.12, 0.94), PLASTER_T, (248, 240, 226))
gbm.box((-0.34, -0.26, 0.94), (0.34, 0.26, 1.00), GOLD_T, (248, 220, 154))
gbm.box((-0.26, -0.18, 1.00), (0.26, 0.18, 1.025), PLASTER_T, (255, 255, 255),
        faces={'z': dict(texture=CERT_T, colour=(255, 255, 255), fit=True)})
gbm.rod((0.18, -0.12, 1.025), (0.24, -0.16, 1.16), 0.01, GOLD_T, (252, 226, 148), sides=5)
gbm.solid((-0.28, -0.20, 0), (0.28, 0.20, 1.02))
gb.occupies((-0.34, -0.26, 0), (0.34, 0.26, 1.16))
gbm.make()

# Plush ivory-and-rose waiting loveseat along south-west wall (facing north toward center aisle!)
sofa = sets.Set(p, 'waiting loveseat', (-10.65, -6.55, F), 90, 71)
sf = sofa.mesh
sf.box((-0.78, -0.34, 0.08), (0.78, 0.32, 0.36), PLASTER_T, (246, 238, 224))
sf.box((-0.74, -0.36, 0.36), (0.74, 0.26, 0.48), CARPET_T, (226, 178, 186))
sf.box((-0.78, 0.18, 0.36), (0.78, 0.34, 0.88), CARPET_T, (218, 166, 176))
sf.box((-0.80, 0.16, 0.88), (0.80, 0.35, 0.94), GOLD_T, (246, 218, 150))
for side in (-1, 1):
    sf.box((side * 0.72 - 0.08, -0.34, 0.08), (side * 0.72 + 0.08, 0.34, 0.64), PLASTER_T, (246, 238, 224))
    sf.box((side * 0.72 - 0.09, -0.35, 0.64), (side * 0.72 + 0.09, 0.35, 0.69), GOLD_T, (246, 218, 150))
for lx in (-0.70, 0.62):
    for ly in (-0.28, 0.22):
        sf.box((lx, ly, 0.0), (lx + 0.08, ly + 0.08, 0.08), GOLD_T, (226, 192, 112))
sf.solid((-0.80, -0.36, 0.0), (0.80, 0.35, 0.94))
sofa.occupies((-0.80, -0.36, 0.0), (0.80, 0.35, 0.94))
sf.make()

# Entrance silk flower urns framing the west entry vestibule (well clear of double door swing!)
flower_urn(-12.75, 0.65, F, tall=0.92, seed=13)
flower_urn(-12.75, -6.20, F, tall=0.92, seed=14)

# Burgundy-rose entrance doormat just inside west double doors (UV rotated 90 deg!)
dmat = sets.Set(p, 'entrance mat', (0, 0, 0), 270, 72)
dmat.mesh.face([(-13.40, YC - 1.25, F + 0.006), (-12.30, YC - 1.25, F + 0.006),
                (-12.30, YC + 1.25, F + 0.006), (-13.40, YC + 1.25, F + 0.006)],
               (0, 0, 1), MAT_T, uv=[(0, 0), (0, 1), (1, 1), (1, 0)])
dmat.mesh.make()

# ---------------------------------------------------------------------------------------------------- tiny north-wing office
# 1. Chrome garment rack of RENTAL VEILS & JACKETS along west wall of office (x = -11.02, y = 2.65..5.65)
rack = sets.Set(p, 'veil and jacket rack', (-10.95, 4.15, F), 270, 80)
rm = rack.mesh
# Rack spans local y = -1.35 to +1.35 (2.70 m long!), height 1.78 m
rm.box((-0.26, -1.42, 0.0), (0.26, -1.34, 0.05), STEEL, (120, 124, 130))
rm.box((-0.26, 1.34, 0.0), (0.26, 1.42, 0.05), STEEL, (120, 124, 130))
rm.rod((0.0, -1.38, 0.05), (0.0, -1.38, 1.78), 0.025, STEEL, (196, 200, 206), sides=8)
rm.rod((0.0, 1.38, 0.05), (0.0, 1.38, 1.78), 0.025, STEEL, (196, 200, 206), sides=8)
rm.rod((0.0, -1.38, 1.76), (0.0, 1.38, 1.76), 0.025, GOLD_T, (246, 218, 150), sides=8)
# Hanging rental tuxedo jackets on south half (black, ivory, burgundy, navy — 1992 Vegas tuxedos!)
jackets = (
    (-1.05, (42, 40, 44)), (-0.82, (46, 44, 48)), (-0.59, (242, 234, 216)),
    (-0.36, (122, 44, 54)), (-0.13, (238, 228, 210)), (0.10, (44, 50, 68)),
)
for jy, col in jackets:
    rm.rod((0.0, jy, 1.76), (0.0, jy, 1.66), 0.008, STEEL, (190, 194, 198), sides=5)  # wire hanger
    rm.box((-0.22, jy - 0.065, 1.00), (0.22, jy + 0.065, 1.66), PLASTER_T, col)
    rm.box((-0.07, jy - 0.072, 1.40), (0.07, jy + 0.072, 1.64), PLASTER_T, (248, 244, 238))  # white shirt V
    rm.box((-0.025, jy - 0.078, 1.56), (0.025, jy + 0.078, 1.60), PLASTER_T, (148, 42, 54))   # bow tie
# Hanging sheer ivory bridal veils on north half!
for vy, vlen, col in (
    (0.45, 1.05, (250, 244, 236)), (0.72, 1.28, (248, 238, 228)),
    (0.98, 1.15, (252, 246, 240)), (1.20, 0.92, (246, 232, 234)),
):
    rm.rod((0.0, vy, 1.76), (0.0, vy, 1.66), 0.008, GOLD_T, (248, 222, 150), sides=5)
    rm.box((-0.20, vy - 0.07, 1.66 - vlen), (0.20, vy + 0.07, 1.66), CURT_T, col)
    # Pearled headband tiara bar
    rm.box((-0.14, vy - 0.08, 1.62), (0.14, vy + 0.08, 1.68), GOLD_T, (252, 228, 158))
rm.solid((-0.26, -1.42, 0.0), (0.26, 1.42, 1.80))
rack.occupies((-0.28, -1.44, 0.0), (0.28, 1.44, 1.84))
rm.make()

# 2. Tiny office reception desk (east side of office, facing west toward garment rack & archway!)
# Set at (-8.12, 4.35, F), facing=0 -> wait: facing=270 puts -y south, +y north, -x west, +x east.
# Put desk flush along east wall x = -7.45 (OFF_X1) -> center x = -7.85, depth 0.72 m, width 1.64 m along y!
desk = sets.Set(p, 'office desk', (OFF_X1 - 0.36, 4.35, F), 270, 81)
dm = desk.mesh
dm.box((-0.34, -0.82, 0.0), (0.34, -0.34, 0.72), PLASTER_T, (244, 236, 220))   # drawer pedestal
dm.box((-0.34, 0.34, 0.0), (0.34, 0.82, 0.72), PLASTER_T, (244, 236, 220))     # cabinet pedestal
dm.box((-0.36, -0.84, 0.72), (0.36, 0.84, 0.76), WOOD_T, (216, 180, 132))      # warm honey desk top
# Gold drawer pulls
for dz in (0.20, 0.42, 0.62):
    dm.box((-0.36, -0.66, dz), (-0.34, -0.50, dz + 0.03), GOLD_T, (248, 222, 152))
dm.box((-0.36, 0.50, 0.56), (-0.34, 0.66, 0.59), GOLD_T, (248, 222, 152))
# Open marriage certificate ledger + brass cash box + ink stamp pad + stack of envelopes
dm.box((-0.18, -0.22, 0.76), (0.18, 0.22, 0.785), PLASTER_T, (255, 255, 255),
       faces={'z': dict(texture=CERT_T, colour=(255, 255, 255), fit=True)})
dm.box((-0.16, -0.68, 0.76), (0.16, -0.38, 0.90), GOLD_T, (226, 192, 112))      # brass cash box
dm.box((-0.12, -0.64, 0.90), (0.12, -0.42, 0.92), GOLD_T, (248, 224, 158))
dm.box((-0.14, 0.36, 0.76), (0.04, 0.52, 0.81), PLASTER_T, (148, 48, 62))        # ink stamp pad
dm.box((0.08, 0.38, 0.76), (0.24, 0.62, 0.84), PLASTER_T, (246, 238, 222))     # blank envelopes stack
dm.solid((-0.36, -0.84, 0.0), (0.36, 0.84, 0.76))
desk.occupies((-0.36, -0.84, 0.0), (0.36, 0.84, 0.95))
dm.make()
# Vintage desk telephone on the north corner of the desk
sets.telephone(p, (OFF_X1 - 0.34, 4.95, F + 0.76), 180, (226, 214, 192), seed=82)
# Small clerk chair in front of the desk (facing east +x toward the desk!)
white_chair(OFF_X1 - 1.18, 4.35, facing_deg=0, seed=83)

# 3. Filing cabinet + spare silk bouquet box beside the office south-east corner (clear of doorway!)
cab = sets.Set(p, 'office filing cabinet', (OFF_X1 - 0.28, 2.30, F), 270, 84)
cbm = cab.mesh
cbm.box((-0.26, -0.28, 0.0), (0.26, 0.28, 1.32), PLASTER_T, (226, 218, 204))
for dz in (0.12, 0.42, 0.72, 1.02):
    cbm.box((-0.28, -0.24, dz), (-0.26, 0.24, dz + 0.26), PLASTER_T, (242, 234, 218))
    cbm.box((-0.30, -0.07, dz + 0.14), (-0.28, 0.07, dz + 0.17), GOLD_T, (248, 222, 152))
# Cardboard box of spare silk flowers on top
cbm.box((-0.18, -0.20, 1.32), (0.18, 0.20, 1.54), WOOD_T, (206, 180, 140))
silk_bouquet(cbm, 0.0, 0.0, 1.52, scale=0.82, seed=85)
cbm.solid((-0.26, -0.28, 0.0), (0.26, 0.28, 1.32))
cab.occupies((-0.28, -0.28, 0.0), (0.28, 0.28, 1.78))
cbm.make()

# Small framed floor mirror near north-east office corner (so brides can check their veil!)
mir = sets.Set(p, 'dressing mirror', (-10.85, 6.28, F), 270, 86)
mm = mir.mesh
mm.box((-0.06, -0.34, 0.0), (0.06, 0.34, 0.05), GOLD_T, (240, 212, 142))
mm.box((-0.04, -0.32, 0.05), (0.04, -0.26, 1.72), GOLD_T, (248, 222, 154))
mm.box((-0.04, 0.26, 0.05), (0.04, 0.32, 1.72), GOLD_T, (248, 222, 154))
mm.box((-0.04, -0.32, 1.66), (0.04, 0.32, 1.72), GOLD_T, (248, 222, 154))
mm.box((-0.03, -0.26, 0.05), (0.03, 0.26, 1.66), STEEL, (204, 212, 218))
mm.solid((-0.06, -0.34, 0.0), (0.06, 0.34, 1.72))
mir.occupies((-0.08, -0.34, 0.0), (0.08, 0.34, 1.74))
mm.make()

# ---------------------------------------------------------------------------------------------------- signs & wall decor
def hang(x, y, z, facing, texture, width, height, name):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 90)
    hw, hh = width / 2, height / 2
    s.mesh.box((-hw - 0.03, -0.025, z - F - hh - 0.03), (hw + 0.03, 0.005, z - F + hh + 0.03), GOLD_T, (238, 208, 134))
    q = [(-hw, -0.03, z - F - hh), (hw, -0.03, z - F - hh), (hw, -0.03, z - F + hh), (-hw, -0.03, z - F + hh)]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# Price list prominent inside chapel south wall (visible on entry!) and smaller copy in office
hang(-11.45, Y0 + 0.03, F + 1.68, 90, PRICE_T, 1.06, 1.06, 'price_list_nave')
hang(OFF_X1 - 0.03, 3.25, F + 1.68, 180, PRICE_T, 0.84, 0.84, 'price_list_office')
hang((ARCH_X0 + ARCH_X1) / 2, Y1 - 0.03, ARCH_Z1 + 0.42, 270, 'qw_office_sign', 1.48, 0.34, 'office_banner')
hang(-10.85, Y1 - 0.03, F + 1.56, 270, 'qw_hours', 0.56, 0.56, 'hours')
hang(OFF_X0 + 0.03, 4.15, F + 2.08, 0, 'qw_rack_sign', 0.72, 0.36, 'rack_sign')
hang(OFF_X1 - 0.03, 5.75, F + 1.64, 180, CAL_T, 0.52, 0.52, 'calendar')

# ---------------------------------------------------------------------------------------------------- lighting (3 gold chandeliers + sconces!)
chands = sets.Set(p, 'chandeliers', (0, 0, 0), 270, 95)
chm = chands.mesh
for lx in (-10.80, -7.65, -4.55):
    # Chain rod down from HIGH_Z (-3.12) to chandelier ring (z = -5.18 -> 3.75 m above floor!)
    cz = -5.18
    chm.box((lx - 0.018, YC - 0.018, cz + 0.42), (lx + 0.018, YC + 0.018, HIGH_Z), GOLD_T, (240, 210, 134), skip='zZ')
    chm.rod((lx, YC, cz + 0.36), (lx, YC, cz + 0.46), 0.13, GOLD_T, (248, 222, 152), sides=6)
    chm.rod((lx, YC, cz), (lx, YC, cz + 0.10), 0.09, GOLD_T, (248, 222, 152), sides=6)
    # 6 curved candle arms with glowing opal bulbs (lean boxes for city budget!)
    for i in range(6):
        ang = i * math.pi / 3.0
        ax, ay = lx + 0.48 * math.cos(ang), YC + 0.48 * math.sin(ang)
        chm.rod((lx, YC, cz + 0.06), (ax, ay, cz + 0.06), 0.016, GOLD_T, (246, 218, 146), sides=4)
        chm.box((ax - 0.052, ay - 0.052, cz + 0.06), (ax + 0.052, ay + 0.052, cz + 0.22), PLASTER_T, (255, 240, 198), light=1.8)
        chm.box((ax - 0.066, ay - 0.066, cz + 0.03), (ax + 0.066, ay + 0.066, cz + 0.065), GOLD_T, (248, 222, 152))
# Subtle warm brass wall sconces along nave side walls & inside office
for sx in (-11.30, -8.25, -5.20):
    for sy, dir_y in ((Y0 + 0.05, 1), (Y1 - 0.05, -1)):
        if sy > 0 and sx > ARCH_X0 - 0.25 and sx < ARCH_X1 + 0.25:
            continue
        chm.box((sx - 0.06, sy - 0.03, F + 1.80), (sx + 0.06, sy + 0.03, F + 2.02), GOLD_T, (248, 222, 152))
        chm.box((sx - 0.05, sy + dir_y * 0.10 - 0.05, F + 1.94), (sx + 0.05, sy + dir_y * 0.10 + 0.05, F + 2.12), PLASTER_T, (255, 238, 192), light=1.7)
# Office ceiling globe lantern
chm.rod((-9.22, 4.15, OFF_HIGH_Z), (-9.22, 4.15, OFF_HIGH_Z - 0.48), 0.02, GOLD_T, (246, 218, 146), sides=6)
chm.box((-9.22 - 0.15, 4.15 - 0.15, OFF_HIGH_Z - 0.72), (-9.22 + 0.15, 4.15 + 0.15, OFF_HIGH_Z - 0.48), PLASTER_T, (255, 242, 206), light=1.8)
chm.make()

# ---------------------------------------------------------------------------------------------------- people (minister + guests!)
# Clerk = 147 (suit & tie wedding minister standing beside altar lectern facing west!)
# Crowd = woman admiring the heart arch + waiting groom/guest near guestbook
CLERK = (-3.75, -1.65)
PAY = (-4.95, -2.76)
NODES = [
    (-14.90, YC), (-12.30, YC), (-10.20, YC), (-7.20, YC), (-4.95, YC),
    (-9.25, 0.85), (-9.25, 2.55), (-9.25, 4.25), (-10.60, -4.60),
]
LINKS = '1-2,2-3,3-4,4-5,3-6,6-7,7-8,3-9'
# Exits tucked out of sight behind the west facade wings!
EXITS = [(-17.80, -14.50), (-17.80, 12.50)]
SPOTS = [(5, 90), (8, 90), (9, 270), (7, 180)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, OFF_Y1, HIGH_Z + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.QuickWeddingLV]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.QuickWeddingLV]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,45
Clerk=147, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=5, %.0f
''' % (box, ANGLE % 360, node(-8.0, YC), *local(*CLERK, F + 1.0), turn(180), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(90))

CROWD = [
    (150, (-10.65, -6.20), 0, 'PED, SEAT_idle'),                # bride/guest waiting on the south-west loveseat
    (192, (-10.18, 4.15), 270, 'COP_AMBIENT, Copbrowse_loop'),  # woman checking the rental veils & jackets (clear of path!)
]
p.ini += '\n[Crowd.QuickWeddingLV]\nRadius=45\nCenter=%s\n' % node(-8.0, YC) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(-15.5, YC, GROUND_Z + 0.5)
p.opening((-14.32, PDOOR_Y0 + 0.03, F), (X0, PDOOR_Y1 - 0.03, F + 2.07), axis=0)
p.opening((-14.08, W_WIN_Y0, W_WIN_Z0), (X0, W_WIN_Y1, W_WIN_Z1), axis=0)
p.opening((N_WIN_X0, OFF_Y1, N_WIN_Z0), (N_WIN_X1, 6.96, N_WIN_Z1), axis=1)
p.opening((ARCH_X0, Y1, F), (ARCH_X1, OFF_Y0 + 0.04, ARCH_Z1), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'west door inside': (-12.30, YC),
    'vestibule': (-10.80, YC),
    'guestbook': (-11.00, -5.00),
    'price list': (-11.20, -6.00),
    'altar front': (-4.95, YC),
    'organ front': (-3.00, -5.20),
    'office archway': (-9.25, 1.65),
    'office center': (-9.25, 3.80),
    'rental rack': (-10.10, 4.15),
    'office desk': (-9.25, 4.35),
    'office window': (-9.20, 6.00),
    'north aisle': (-6.50, 0.90),
    'south aisle': (-6.50, -6.45),
}.items()}

EYES = [local(*q) for q in (
    (-12.30, YC, F + 1.65), (-10.00, YC, F + 1.65), (-6.00, YC, F + 1.65),
    (-4.80, YC, F + 1.65), (-3.60, -4.80, F + 1.65), (-9.25, 0.90, F + 1.65),
    (-9.25, 3.10, F + 1.65), (-9.25, 5.40, F + 1.65), (-10.50, -4.60, F + 1.65),
    (-11.80, -3.90, F + 1.65), (-11.80, -0.60, F + 1.65), (-6.50, -6.30, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-27.5, YC, GROUND_Z + 2.4), (-13.6, YC, GROUND_Z + 2.5), (1280, 800), 60)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-8.2, -0.8, GROUND_Z + 22.0), (-8.2, -0.75, GROUND_Z), (1280, 800), 54, cut=B.position[2] - 4.80)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-12.50, YC + 0.15, F + 1.72), (-2.30, YC, F + 1.95), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-10.50, 2.35, F + 1.65), (-8.65, 5.60, F + 1.35), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    organ = look((-5.00, -4.35, F + 1.65), (-2.75, -6.65, F + 1.30), (1280, 800), 75)
    organ.save(os.path.join(folder, 'organ.png'))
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
