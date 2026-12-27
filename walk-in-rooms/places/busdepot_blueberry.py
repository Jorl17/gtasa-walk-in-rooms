"""Blueberry Bus Depot (Red County Transit): waiting room and ticket office in the west-central bay of ce_busdepot.

A 1992 rural county transit waiting room fitted behind the single green steel street door and wide barred office window on
the west face of ce_busdepot in Blueberry. Features single-colour speckled terrazzo tiles, floor-to-ceiling painted concrete
block walls, a ribbed concrete ceiling with galvanized duct and green enamel dish pendant lamps matching the exterior green
doors, a walnut-and-sage ticket counter with glass partition, brass pass-through slot and compact retro register, a
departures board (with one small joke: Route 42 delayed by a cow), an analog station clock, a San Andreas route map, a
dispatch desk with vintage PC and CB radio, parcel & lost-and-found shelves, a bank of numbered coin-op steel luggage
lockers, a Sprunk vending machine, a wall-mounted payphone booth, three classic oak-and-iron waiting benches, vintage
suitcases, a reading table with coffee and magazines, and a real see-through barred window and swinging clear street door.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import pictures
import scene
import sets
import txd
from place import Place

p = Place('BusDepotBlueberry', 'ce_busdepot', (308, -169), 101280, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of ce_busdepot (aligned with world axes; ground apron outside is at z = -3.789):
F, H = -3.64, -0.25                  # 15 cm threshold step from concrete apron; 3.39 m clear ceiling
X0, X1 = -10.10, -3.45               # inner faces of west street wall and east back wall (6.65 m deep; generous 1.0 m staff aisle)
Y0, Y1 = -4.60, 4.10                 # inner faces of south and north walls (8.70 m long)
OUT_W = -10.218                      # exact outer face of west wall of ce_busdepot

# Exact painted door and window bounds measured from ce_busdepot:
DOOR_RAW = (-1.502, -0.202, -0.380)  # inddoor1 single green steel door (1.30 m wide, top shadow at -0.380)
DOOR_C = -0.852
DOOR_OPEN_W = 0.89                   # 0.89 x 2.07 opening so 0.95 x 2.10 'shop_narrow' overlaps 3.0 cm on all 3 sides
DOOR = (DOOR_C - DOOR_OPEN_W / 2, DOOR_C + DOOR_OPEN_W / 2, F + 2.07)

WIN_Y0, WIN_Y1 = 1.307, 3.610        # inwindow1shdw wide barred office window (2.303 m wide)
WIN_Z0, WIN_Z1 = -2.519, -0.737      # sill 1.25 m above floor, head 3.03 m above floor
WIN_GLASS = -10.18

# ---------------------------------------------------------------------------------------------------- textures


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='arialbd', border_w=None):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if border:
        bw = border_w or max(3, h // 32)
        d.rectangle((4, 4, w - 5, h - 5), outline=border, width=bw)
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


# Period 1992 rural transit palette
CREAM = (240, 235, 222)
PLASTER = (242, 237, 224)
SAGE_DARK = (46, 68, 50)        # echoes exterior inddoor1 green doors
DOOR_FRAME_COL = (18, 28, 20)  # deep depot green matching inddoor1 outside in daylight
TRANSOM_COL = (20, 26, 20)     # shadowed upper steel panel above door leaf
SAGE_MID = (88, 114, 94)       # institutional lower wainscot
NAVY = (34, 56, 82)            # transit signage accent
AMBER = (228, 182, 74)         # timetable / departure board highlight
RUST = (154, 66, 48)
INK = (34, 36, 38)
WALNUT = (96, 66, 44)
OAK_LIGHT = (176, 134, 88)
LOCKER_GREY = (104, 114, 108)
STEEL_DARK = (54, 58, 62)
STEEL = sets.STEEL
WOOD = sets.WOOD
DARK = sets.DARK

# Single-colour muted sage-stone speckled terrazzo tile (clean, never looks like dirt, not checked)
tile = Image.new('RGB', (128, 128), (194, 198, 190))
dt = ImageDraw.Draw(tile)
for g in (0, 63, 64, 127):
    dt.line((0, g, 127, g), fill=(166, 170, 162))
    dt.line((g, 0, g, 127), fill=(166, 170, 162))
rng = np.random.RandomState(21)
t_arr = np.asarray(tile, float) + rng.normal(0, 4.0, (128, 128, 1))
# subtle warm & cool terrazzo flecks
for _ in range(140):
    fx, fy = rng.randint(2, 126), rng.randint(2, 126)
    t_arr[fy:fy + 2, fx:fx + 2] += rng.choice([-24, -14, 16, 24])
FLOOR_T = p.texture('bb_floor', Image.fromarray(np.clip(t_arr, 0, 255).astype(np.uint8)), plain=True)

# Warm off-white plaster texture used on trim, signs, and counter panels
p_arr = np.random.RandomState(22).normal(236, 3, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('bb_paint', Image.fromarray(np.clip(p_arr, 0, 255).astype(np.uint8)), plain=True)

# Warm oak wood grain for benches, counter & frames
o_rng = np.random.RandomState(24)
o_arr = np.zeros((128, 128, 3), dtype=float)
o_arr[:, :] = (162, 118, 72)
for y in range(0, 128, 2):
    o_arr[y:y + 2, :] += o_rng.uniform(-7, 7)
for x in range(0, 128, 32):
    o_arr[:, x:x + 1] -= 22
o_arr += o_rng.normal(0, 3, (128, 128, 1))
OAK_T = p.texture('bb_oak', Image.fromarray(np.clip(o_arr, 0, 255).astype(np.uint8)), plain=True)

# Dark forest-green painted steel texture matching ce_busdepot's inddoor1 doors outside
df_arr = np.random.RandomState(25).normal(0, 4, (64, 64, 1)) + np.array([[[34, 62, 38]]])
DOORFRAME_T = p.texture('bb_doorframe', Image.fromarray(np.clip(df_arr, 0, 255).astype(np.uint8)), plain=True)
# Ribbed commercial charcoal doormat
mat = Image.new('RGB', (64, 64), (58, 60, 62))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(36, 38, 40))
MAT_T = p.texture('bb_mat', mat, plain=True)

# Departures & Arrivals board (512 x 256) — ONE small joke on Route 42!
dep = Image.new('RGB', (512, 256), (26, 32, 38))
dd = ImageDraw.Draw(dep)
dd.rectangle((4, 4, 507, 251), outline=(146, 152, 158), width=5)
dd.rectangle((9, 9, 502, 50), fill=NAVY)
dd.text((256, 30), 'RED COUNTY TRANSIT  -  DEPARTURES', font=font(21, 'arialbd'), fill=AMBER, anchor='mm')
dd.text((34, 68), 'RT', font=font(15), fill=(178, 192, 206), anchor='lm')
dd.text((88, 68), 'DESTINATION', font=font(15), fill=(178, 192, 206), anchor='lm')
dd.text((294, 68), 'TIME', font=font(15), fill=(178, 192, 206), anchor='lm')
dd.text((374, 68), 'BAY', font=font(15), fill=(178, 192, 206), anchor='lm')
dd.text((426, 68), 'STATUS', font=font(15), fill=(178, 192, 206), anchor='lm')
dd.line((18, 82, 494, 82), fill=(102, 114, 126), width=2)
routes = [
    ('12', 'Dillimore / Palomino', '09:30', '1', 'BOARDING', (136, 224, 148)),
    ('42', 'Angel Pine', '09:45', '2', 'DELAY (COW)', AMBER),
    ('08', 'Montgomery Loop', '10:05', '1', 'ON TIME', CREAM),
    ('19', 'Los Santos (Market)', '10:30', '3', 'ON TIME', CREAM),
    ('31', 'San Fierro Express', '11:15', '2', 'ON TIME', CREAM),
    ('55', 'Fort Carson / LV', '12:40', '3', 'DAILY', (188, 202, 214)),
]
for i, (rt, dest, tm, bay, st, st_col) in enumerate(routes):
    y = 102 + i * 24
    if i % 2:
        dd.rectangle((14, y - 10, 498, y + 12), fill=(34, 42, 48))
    dd.text((36, y), rt, font=font(16), fill=AMBER, anchor='lm')
    dd.text((88, y), dest, font=font(16), fill=CREAM, anchor='lm')
    dd.text((294, y), tm, font=font(16), fill=CREAM, anchor='lm')
    dd.text((386, y), bay, font=font(16), fill=AMBER, anchor='mm')
    dd.text((414, y), st, font=font(13), fill=st_col, anchor='lm')
DEP_T = p.texture('bb_departures', dep)

# Analog 1992 station wall clock (9:22)
clk = Image.new('RGB', (256, 256), PLASTER)
dck = ImageDraw.Draw(clk)
dck.ellipse((8, 8, 248, 248), fill=(246, 244, 236), outline=STEEL_DARK, width=14)
for h_i in range(12):
    ang = math.radians(h_i * 30 - 90)
    r0 = 90 if h_i % 3 == 0 else 96
    w_l = 6 if h_i % 3 == 0 else 3
    dck.line((128 + r0 * math.cos(ang), 128 + r0 * math.sin(ang),
              128 + 108 * math.cos(ang), 128 + 108 * math.sin(ang)), fill=INK, width=w_l)
for num, h_i in [('12', 0), ('3', 3), ('6', 6), ('9', 9)]:
    ang = math.radians(h_i * 30 - 90)
    dck.text((128 + 70 * math.cos(ang), 128 + 70 * math.sin(ang)), num, font=font(24), fill=INK, anchor='mm')
# Hour hand (9:22)
ha = math.radians((9 + 22 / 60) * 30 - 90)
dck.line((128, 128, 128 + 56 * math.cos(ha), 128 + 56 * math.sin(ha)), fill=INK, width=9)
# Minute hand (:22)
ma = math.radians(22 * 6 - 90)
dck.line((128, 128, 128 + 86 * math.cos(ma), 128 + 86 * math.sin(ma)), fill=INK, width=6)
# Red second hand
sa = math.radians(8 * 6 - 90)
dck.line((128, 128, 128 + 92 * math.cos(sa), 128 + 92 * math.sin(sa)), fill=RUST, width=2)
dck.ellipse((119, 119, 137, 137), fill=INK)
CLOCK_T = p.texture('bb_clock', clk)

# August 1992 Blueberry wall calendar
cal = Image.new('RGB', (256, 256), (242, 238, 228))
dca = ImageDraw.Draw(cal)
dca.rectangle((0, 0, 255, 72), fill=NAVY)
dca.text((128, 28), 'BLUEBERRY DEPOT', font=font(21), fill=CREAM, anchor='mm')
dca.text((128, 54), 'AUGUST 1992', font=font(17), fill=AMBER, anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dca.text((22 + i * 35, 92), ch, font=font(15), fill=RUST if i == 0 else NAVY, anchor='mm')
dca.line((10, 105, 246, 105), fill=(176, 172, 162), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 12:
            dca.ellipse((x - 11, y - 9, x + 11, y + 9), outline=RUST, width=2)
        dca.text((x, y), str(day), font=font(14), fill=INK, anchor='mm')
        day += 1
dca.rectangle((2, 2, 253, 253), outline=WALNUT, width=4)
CAL_T = p.texture('bb_calendar', cal)

# Signage
sign('bb_ext_sign', (512, 128), NAVY, [
    (0.38, 'BLUEBERRY BUS DEPOT', .38, CREAM),
    (0.74, 'RED COUNTY TRANSIT', .22, AMBER),
], border=AMBER, face='arialbd', border_w=4)
sign('bb_tickets', (512, 128), NAVY, [(0.5, 'TICKETS  &  PARCELS', .44, AMBER)], border=CREAM, border_w=4)
sign('bb_lockers', (512, 128), SAGE_DARK, [(0.5, 'LUGGAGE LOCKERS  -  25c', .42, CREAM)], border=AMBER, border_w=4)
sign('bb_phone', (256, 128), NAVY, [(0.5, 'TELEPHONE', .40, CREAM)], border=AMBER, border_w=4)
sign('bb_hours', (256, 256), CREAM, [
    (0.16, 'DEPOT HOURS', .16, NAVY),
    (0.36, 'Mon - Sat', .12, INK),
    (0.49, '5:30 am - 9:00 pm', .10, SAGE_DARK),
    (0.65, 'Sunday', .12, INK),
    (0.78, '7:00 am - 7:00 pm', .10, SAGE_DARK),
    (0.91, 'No smoking inside', .08, RUST),
], border=NAVY, border_w=5)
sign('bb_fares', (256, 256), (242, 238, 226), [
    (0.14, 'ONE-WAY FARES', .14, NAVY),
    (0.31, 'Dillimore      $1.25', .10, INK),
    (0.44, 'Montgomery     $1.50', .10, INK),
    (0.57, 'Palomino       $1.75', .10, INK),
    (0.70, 'Angel Pine     $3.50', .10, INK),
    (0.83, 'Los Santos     $4.50', .10, INK),
], border=SAGE_DARK, border_w=5)
sign('bb_notice', (256, 256), (244, 238, 220), [
    (0.16, 'BLUEBERRY', .16, NAVY),
    (0.34, 'County Fair - Sat', .11, INK),
    (0.48, 'Bus 12 runs hourly', .10, SAGE_DARK),
    (0.66, 'Lost: brown scarf', .10, RUST),
    (0.81, 'Claim at desk', .10, INK),
], border=WALNUT, border_w=5)
sign('bb_brochure', (256, 128), CREAM, [
    (0.35, 'FREE MAPS &', .26, NAVY),
    (0.68, 'TIMETABLES', .28, RUST),
], border=NAVY, border_w=3)
# Front graphic for luggage lockers (8 doors in 2x4 grid)
lk = Image.new('RGB', (256, 512), LOCKER_GREY)
dl = ImageDraw.Draw(lk)
for r in range(2):
    for c in range(4):
        x0, y0 = 6 + c * 62, 8 + r * 250
        x1, y1 = x0 + 56, y0 + 240
        dl.rectangle((x0, y0, x1, y1), fill=(116, 126, 120), outline=(58, 66, 62), width=3)
        # number plate
        dl.rectangle((x0 + 16, y0 + 18, x0 + 40, y0 + 38), fill=NAVY)
        dl.text((x0 + 28, y0 + 28), str(r * 4 + c + 1), font=font(14), fill=AMBER, anchor='mm')
        # top & bottom louvers
        for lv in (54, 62, 70, 198, 206, 214):
            dl.line((x0 + 12, y0 + lv, x0 + 44, y0 + lv), fill=(66, 74, 70), width=2)
        # coin slot & chrome handle
        dl.rectangle((x0 + 42, y0 + 108, x0 + 50, y0 + 132), fill=(72, 76, 80), outline=(42, 44, 46))
        dl.rectangle((x0 + 44, y0 + 113, x0 + 48, y0 + 125), fill=(210, 214, 218))
LOCKER_T = p.texture('bb_lockerface', lk)

# Vintage leather suitcase texture
sc_img = Image.new('RGB', (128, 128), (118, 72, 44))
dsc = ImageDraw.Draw(sc_img)
dsc.rectangle((0, 0, 127, 127), outline=(66, 40, 24), width=5)
dsc.rectangle((18, 0, 26, 127), fill=(84, 52, 32))
dsc.rectangle((102, 0, 110, 127), fill=(84, 52, 32))
dsc.rectangle((48, 52, 80, 76), fill=AMBER, outline=(96, 64, 24), width=2)
CASE_T = p.texture('bb_suitcase', sc_img)

# Newspaper / magazine cover
mag = Image.new('RGB', (128, 128), (232, 226, 212))
dmg = ImageDraw.Draw(mag)
dmg.rectangle((4, 4, 123, 28), fill=NAVY)
dmg.text((64, 16), 'RED COUNTY', font=font(13), fill=AMBER, anchor='mm')
dmg.rectangle((12, 38, 116, 76), fill=(120, 142, 126))
for ln in (86, 94, 102, 110):
    dmg.line((12, ln, 116, ln), fill=(84, 84, 82), width=2)
MAG_T = p.texture('bb_mag', mag)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    # Floor-to-ceiling painted porous concrete block (CMU) matching the exterior depot building
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, sets.CINDER, (218, 224, 214), 0.8)
            z = max(z, g1)
    # Dark rubber skirting and clean cornice (no hip-height wainscot break)
    for z0, z1, col, thick in ((F, F + 0.11, STEEL_DARK, 0.02), (H - 0.08, H, (226, 222, 210), 0.025)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PAINT, col)


def solid_wall(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.08 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 0.90)
# Extend threshold out to the outer west wall plane so zero slit shows
flat(OUT_W, DOOR_RAW[0], X0, DOOR_RAW[1], F, True, FLOOR_T, 0.90)
m.solid((X0, Y0, F - 0.14), (X1, Y1, F))

# Safety floor stripe in front of the ticket counter
m.face([(-6.85, -3.65, F + 0.004), (-6.78, -3.65, F + 0.004), (-6.78, 0.25, F + 0.004), (-6.85, 0.25, F + 0.004)],
       (0, 0, 1), PAINT, AMBER, fit=True)

west_holes = [(DOOR[0], DOOR[1], F, DOOR[2]), (WIN_Y0, WIN_Y1, WIN_Z0, WIN_Z1)]
wall(0, X0, Y0, Y1, 1, west_holes)
wall(1, Y1, X0, X1, -1)
wall(0, X1, Y0, Y1, -1)
wall(1, Y0, X0, X1, 1)
solid_wall(0, X0, Y0, Y1, -1, west_holes)
solid_wall(1, Y1, X0, X1, 1)
solid_wall(0, X1, Y0, Y1, 1)
solid_wall(1, Y0, X0, X1, -1)
m.make()

# Bare poured concrete ceiling with ribs, galvanized ventilation duct and steel utility pipes
sets.ceiling(p, (X0, Y0), (X1, Y1), H, style='concrete', colour=(226, 224, 216), seed=10)

# ---------------------------------------------------------------------------------------------------- windows & door
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)
fm = frames.mesh

# Real industrial barred window matching ce_busdepot's inwindow1shdw (2.303 x 1.782 m)
fm.box((WIN_GLASS - 0.04, WIN_Y0, WIN_Z0), (WIN_GLASS + 0.04, WIN_Y1, WIN_Z0 + 0.05), PAINT, STEEL_DARK)
fm.box((WIN_GLASS - 0.04, WIN_Y0, WIN_Z1 - 0.05), (WIN_GLASS + 0.04, WIN_Y1, WIN_Z1), PAINT, STEEL_DARK)
fm.box((WIN_GLASS - 0.04, WIN_Y0, WIN_Z0), (WIN_GLASS + 0.04, WIN_Y0 + 0.05, WIN_Z1), PAINT, STEEL_DARK)
fm.box((WIN_GLASS - 0.04, WIN_Y1 - 0.05, WIN_Z0), (WIN_GLASS + 0.04, WIN_Y1, WIN_Z1), PAINT, STEEL_DARK)
# Center mullion + horizontal transom bar
mid_y = (WIN_Y0 + WIN_Y1) / 2
mid_z = (WIN_Z0 + WIN_Z1) / 2
fm.box((WIN_GLASS - 0.03, mid_y - 0.022, WIN_Z0), (WIN_GLASS + 0.03, mid_y + 0.022, WIN_Z1), PAINT, STEEL_DARK)
fm.box((WIN_GLASS - 0.03, WIN_Y0, mid_z - 0.018), (WIN_GLASS + 0.03, WIN_Y1, mid_z + 0.018), PAINT, STEEL_DARK)
# Slim outer security bars echoing the original depot window
for i in range(1, 8):
    by = WIN_Y0 + i * (WIN_Y1 - WIN_Y0) / 8
    fm.rod((OUT_W + 0.005, by, WIN_Z0 + 0.04), (OUT_W + 0.005, by, WIN_Z1 - 0.04), 0.010, STEEL, (118, 122, 124), sides=6)
# Warm oak interior windowsill
fm.box((X0, WIN_Y0 - 0.04, WIN_Z0 - 0.04), (X0 + 0.07, WIN_Y1 + 0.04, WIN_Z0 + 0.005), OAK_T, (218, 194, 162))

glass.mesh.face([(WIN_GLASS, WIN_Y0, WIN_Z0), (WIN_GLASS, WIN_Y1, WIN_Z0),
                 (WIN_GLASS, WIN_Y1, WIN_Z1), (WIN_GLASS, WIN_Y0, WIN_Z1)],
                (1, 0, 0), 'a51_glass', (215, 224, 230), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
glass.mesh.solid((WIN_GLASS - 0.02, WIN_Y0, WIN_Z0), (WIN_GLASS + 0.02, WIN_Y1, WIN_Z1))

# Deep depot-green steel jambs and transom matching ce_busdepot's inddoor1 double door
# Offset 1.2 cm inside outer plane and 1.2 cm outside inner wall so zero faces are coplanar; transom extends past lintel to close top slit
fm.box((OUT_W + 0.012, DOOR_RAW[0] + 0.008, F + 0.006), (X0 - 0.012, DOOR[0], DOOR_RAW[2] + 0.015), DOORFRAME_T, (255, 255, 255), solid=True)
fm.box((OUT_W + 0.012, DOOR[1], F + 0.006), (X0 - 0.012, DOOR_RAW[1] - 0.008, DOOR_RAW[2] + 0.015), DOORFRAME_T, (255, 255, 255), solid=True)
fm.box((OUT_W + 0.012, DOOR[0], DOOR[2]), (X0 - 0.012, DOOR[1], DOOR_RAW[2] + 0.015), DOORFRAME_T, (215, 220, 215), solid=True)
# Dark concrete threshold sill flush inside the doorway reveal (never protrudes outside ce_busdepot; top 5 mm below floor face)
fm.box((OUT_W + 0.006, DOOR_RAW[0] + 0.008, -3.72), (X0, DOOR_RAW[1] - 0.008, F - 0.005), PAINT, (108, 108, 102), solid=True)
frames.mesh.make()
glass.mesh.make(glass=True)

main_door = p.door('shop_narrow', (-10.155, DOOR_C - 0.475, F), 90)

# Exterior sign mounted cleanly on the west concrete wall right above the entrance door (proud of wall face to avoid flicker)
_sw, _sh, _sd0, _sd1 = 2.40, 0.56, 0.075, 0.032
_sz0 = DOOR_RAW[2] + 0.14
_sv = np.array([
    [-_sd0, -_sw / 2, _sz0], [-_sd0, _sw / 2, _sz0], [-_sd0, _sw / 2, _sz0 + _sh], [-_sd0, -_sw / 2, _sz0 + _sh],
    [-_sd1, -_sw / 2, _sz0], [-_sd1, _sw / 2, _sz0], [-_sd1, _sw / 2, _sz0 + _sh], [-_sd1, -_sw / 2, _sz0 + _sh],
], float)
_st = np.array([[0, 3, 2], [0, 2, 1], [4, 5, 6], [4, 6, 7], [0, 4, 7], [0, 7, 3],
                [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[1, 1], [0, 1], [0, 0], [1, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('bb_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT, (*NAVY, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (OUT_W, 0.35, 0.0))

# ---------------------------------------------------------------------------------------------------- cut ce_busdepot
parts = []
vis_holes = [
    ((OUT_W - 0.05, DOOR_RAW[0], F + 0.002), (X0 + 0.01, DOOR_RAW[1], DOOR_RAW[2] + 0.01)),
    ((OUT_W - 0.05, WIN_Y0, WIN_Z0), (X0 + 0.01, WIN_Y1, WIN_Z1)),
]
col_holes = [
    ((OUT_W - 0.20, DOOR_RAW[0], F - 0.05), (X0 + 0.02, DOOR_RAW[1], DOOR_RAW[2] + 0.02)),
    ((OUT_W - 0.20, WIN_Y0, WIN_Z0), (X0 + 0.02, WIN_Y1, WIN_Z1)),
]
ROOM = ((X0 - 0.01, Y0 - 0.01, F + 0.005), (X1 + 0.01, Y1 + 0.01, H + 0.02))

for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)
parts.append(cut.frame((OUT_W, DOOR_RAW[0], F - 0.06), (X0, DOOR_RAW[1], DOOR_RAW[2]), 0, 'newall3_16c128', uv=0.25))
parts.append(cut.frame((OUT_W, WIN_Y0, WIN_Z0), (X0, WIN_Y1, WIN_Z1), 0, 'newall3_16c128', uv=0.25))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building
# ce_busdepot occluder [307.943, -169.25, -0.68824] would hide the room in the game
p.map_lines.append('NoOccluder=307.943, -169.25, -0.68824')

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def bench(x, y, facing, length=2.0, seed=0):
    """Classic oak-slat and cast-iron bus-depot waiting bench. Local -y faces forward into the room."""
    s = sets.Set(p, 'bench %d' % seed, (x, y, F), facing, seed)
    bm = s.mesh
    hl = length / 2
    # Seat slats (z = 0.44 m)
    for dy in (-0.36, -0.22, -0.08):
        bm.box((-hl, dy - 0.055, 0.42), (hl, dy + 0.055, 0.46), OAK_T, (214, 182, 138))
    # Backrest slats (slight ergonomic tilt stepped cleanly along y)
    for z, dy in ((0.60, 0.02), (0.74, 0.05), (0.88, 0.08)):
        bm.box((-hl, dy - 0.02, z - 0.055), (hl, dy + 0.02, z + 0.055), OAK_T, (206, 174, 130))
    # Cast-iron leg frames & armrests
    for lx in (-hl + 0.14, 0.0, hl - 0.14):
        bm.box((lx - 0.025, -0.38, 0.0), (lx + 0.025, -0.32, 0.42), STEEL, STEEL_DARK)
        bm.box((lx - 0.025, -0.02, 0.0), (lx + 0.025, 0.04, 0.42), STEEL, STEEL_DARK)
        bm.box((lx - 0.025, -0.40, 0.37), (lx + 0.025, 0.06, 0.42), STEEL, STEEL_DARK)
        bm.box((lx - 0.022, 0.02, 0.42), (lx + 0.022, 0.09, 0.92), STEEL, STEEL_DARK)
        bm.box((lx - 0.026, -0.38, 0.59), (lx + 0.026, 0.06, 0.63), STEEL, STEEL_DARK)
        bm.box((lx - 0.024, -0.38, 0.42), (lx + 0.024, -0.33, 0.59), STEEL, STEEL_DARK)
    bm.solid((-hl, -0.42, 0), (hl, 0.11, 0.93))
    s.occupies((-hl, -0.42, 0), (hl, 0.11, 0.94))
    bm.make()


def hang(x, y, z, facing, texture, width, height, name):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 16)
    q = [(-width / 2, -0.025, z - F - height / 2), (width / 2, -0.025, z - F - height / 2),
         (width / 2, -0.025, z - F + height / 2), (-width / 2, -0.025, z - F + height / 2)]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# ---------------------------------------------------------------------------------------------------- ticket counter & glass window
# Counter runs N-S from y = -3.85 to +0.25, centered at (-6.00, -1.80).
# With facing = 180: local -y is WEST (customers), +y is EAST (clerk), +x is SOUTH, -x is NORTH.
CTR_X, CTR_Y = -6.16, -1.80
cs = sets.Set(p, 'ticket counter', (CTR_X, CTR_Y, F), 180, 30)
cm = cs.mesh
cm.box((-2.05, -0.36, 0.0), (2.05, 0.36, 0.89), PAINT, SAGE_MID)
cm.box((-2.05, -0.38, 0.0), (2.05, -0.35, 0.12), PAINT, STEEL_DARK)
for u in (-1.58, -0.78, 0.02, 0.82, 1.58):
    cm.box((u - 0.32, -0.385, 0.18), (u + 0.32, -0.36, 0.80), PAINT, SAGE_DARK)
cm.box((-2.10, -0.42, 0.89), (2.10, 0.40, 0.94), OAK_T, (218, 186, 142))

# Framed ticket window screen on the SOUTH half (local x = -0.25..2.02 -> y = -1.55 down to -3.82)
TW0, TW1 = -0.25, 2.02
cm.box((TW0, -0.34, 0.94), (TW0 + 0.06, -0.26, 2.06), PAINT, WALNUT)
cm.box((TW1 - 0.06, -0.34, 0.94), (TW1, -0.26, 2.06), PAINT, WALNUT)
cm.box((TW0, -0.36, 1.98), (TW1, -0.24, 2.10), PAINT, WALNUT)
# Slim mid-bars & pass-through tray slot (0.94..1.14 left open!)
cm.box((TW0 + 0.06, -0.32, 1.14), (TW1 - 0.06, -0.28, 1.18), STEEL, STEEL_DARK)
cm.box((0.86, -0.32, 1.18), (0.91, -0.28, 1.98), STEEL, STEEL_DARK)
# Ticket pass-through tray
cm.box((0.36, -0.40, 0.94), (0.78, -0.06, 0.96), STEEL, (192, 198, 204))
# Brass-and-navy sign mounted along the top header of the ticket window (facing customer west = 'y')
cm.box((TW0 + 0.22, -0.38, 1.98), (TW1 - 0.22, -0.34, 2.24), PAINT, NAVY,
       faces={'y': dict(texture='bb_tickets', colour=(255, 255, 255), fit=True)})

# Open checkout north end items: service bell & paper bus ticket stacks
cm.rod((-0.56, -0.18, 0.94), (-0.56, -0.18, 0.995), 0.048, STEEL, (218, 182, 86), sides=10)
cm.rod((-0.56, -0.18, 0.995), (-0.56, -0.18, 1.012), 0.015, STEEL, (226, 194, 98), sides=8)
for i in range(4):
    cm.box((-0.96 + i * 0.012, -0.22, 0.94 + i * 0.016), (-0.72 + i * 0.012, -0.02, 0.954 + i * 0.016),
           PAINT, (238, 232, 208) if i % 2 else AMBER)
# Small stack of brochures on customer edge
cm.box((-1.92, -0.34, 0.94), (-1.68, -0.12, 1.00), MAG_T, (255, 255, 255), fit=True)

# Compact 1980s/90s retro register merged into counter (spin=180 puts keys east toward clerk!)
sets._build_till(cs, -1.32, 0.04, 0.94, 'retro', spin=180)
cm.solid((-2.08, -0.40, 0), (2.08, 0.38, 0.94))
cm.solid((TW0, -0.35, 1.14), (TW1, -0.25, 2.10))
cs.occupies((-2.08, -0.40, 0), (2.08, 0.38, 2.28))
cm.make()

# Vertical glass inside the ticket window (keeps pass-through slot open!)
tglass = sets.Set(p, 'ticket glass', (CTR_X, CTR_Y, F), 180, 31)
tglass.mesh.face([(TW0 + 0.06, -0.30, 1.18), (TW1 - 0.06, -0.30, 1.18),
                  (TW1 - 0.06, -0.30, 1.98), (TW0 + 0.06, -0.30, 1.98)],
                 (0, -1, 0), 'a51_glass', (215, 226, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
tglass.mesh.make(glass=True)

sets.cup(p, (CTR_X + 0.16, CTR_Y + 0.80, F + 0.94), 180, (240, 236, 224), mug=True, seed=32)

# ---------------------------------------------------------------------------------------------------- behind counter (dispatch area)
# Rear dispatch desk flush against the east wall (local y <= 0 -> inside the room!)
desk = sets.Set(p, 'dispatch desk', (X1, -1.55, F), 180, 35)
dm = desk.mesh
dm.box((-0.80, -0.68, 0.71), (0.80, -0.02, 0.76), OAK_T, (206, 174, 132))
dm.box((-0.78, -0.64, 0.0), (-0.36, -0.06, 0.71), PAINT, STEEL_DARK)
dm.box((0.36, -0.64, 0.0), (0.78, -0.06, 0.71), PAINT, STEEL_DARK)
for z0 in (0.14, 0.36, 0.56):
    dm.box((-0.74, -0.66, z0), (-0.40, -0.64, z0 + 0.14), PAINT, (76, 82, 86))
    dm.box((-0.62, -0.675, z0 + 0.06), (-0.52, -0.66, z0 + 0.08), STEEL, (200, 204, 208))
# Silent vintage CB dispatch radio box with little antenna on north end of desk
dm.box((-0.66, -0.48, 0.76), (-0.32, -0.18, 0.90), STEEL, (46, 50, 54))
dm.box((-0.62, -0.495, 0.79), (-0.44, -0.48, 0.87), PAINT, (124, 178, 128), light=1.2)
dm.rod((-0.38, -0.26, 0.90), (-0.38, -0.26, 1.32), 0.008, STEEL, (196, 200, 204), sides=6)
# Paper logbook & clipboard
dm.box((0.16, -0.50, 0.76), (0.48, -0.22, 0.785), PAINT, CREAM)
dm.solid((-0.80, -0.68, 0), (0.80, -0.02, 0.76))
desk.occupies((-0.80, -0.68, 0), (0.80, -0.02, 1.34))
dm.make()

# Computer terminal on dispatch desk (2190 screen at -y -> facing 180 points west toward clerk!)
prop(2190, X1 - 0.34, -1.55, 180, z=F + 0.76, collide=False)
sets.telephone(p, (X1 - 0.32, -2.05, F + 0.76), 180, (44, 48, 52), seed=36)

# Swivel office chair tucked neatly at the dispatch desk's open knee well (y = -1.55, leaving > 0.95 m walkway behind counter!)
# kb_swivelchair1 front is -y -> facing 0 points east toward the PC & desk! Explicit solid box ensures full collision.
_chs = sets.Set(p, 'dispatch chair', (X1 - 1.05, -1.55, F), 0, 37)
_ch = _chs.game(1714, 0, 0, 0)
_chs.occupies((-0.34, -0.34, 0), (0.34, 0.34, 0.96))
_chs.mesh.solid((-0.34, -0.34, 0), (0.34, 0.34, 0.96))
_chs.mesh.make()

# Parcel & lost-and-found shelves against east wall south of dispatch desk (zero clash with counter!)
sets.shelves(p, (X1, -3.55, F), 180, units=2, levels=4, height=1.95, goods=('parcels',),
             frame='metalic_64', colour=(112, 120, 118), seed=38)

# ---------------------------------------------------------------------------------------------------- east wall north: lockers & vending
# Bank of 8 olive-grey steel luggage lockers flush against east wall (local y <= 0 -> inside room!)
lk = sets.Set(p, 'luggage lockers', (X1, 1.95, F), 180, 40)
lm = lk.mesh
lm.box((-0.70, -0.46, 0.0), (0.70, -0.02, 0.08), STEEL, STEEL_DARK)
lm.box((-0.70, -0.46, 0.08), (0.70, -0.02, 1.92), PAINT, LOCKER_GREY,
       faces={'y': dict(texture='bb_lockerface', colour=(255, 255, 255), fit=True)})
lm.box((-0.71, -0.47, 1.92), (0.71, -0.01, 1.96), STEEL, STEEL_DARK)
lm.solid((-0.70, -0.46, 0), (0.70, -0.02, 1.96))
lk.occupies((-0.70, -0.46, 0), (0.70, -0.02, 1.96))
lm.make()

# Sprunk vending machine north of lockers (clear gap between lockers at 2.65 and machine at ~2.80)
sets.drinks_machine(p, (X1, 3.38, F), 180, kinds=('sprunk',), waste_bin=False, seed=42)

# Steel depot waste bin tucked beside lockers (keeps north walkway clear)
wbin = sets.Set(p, 'waste bin', (-4.22, 0.88, F), 180, 43)
wbin.mesh.vessel((0, 0, 0), 0.64, 0.16, 0.19, 0.52, (88, 98, 94), (30, 32, 30))
wbin.mesh.rod((0, 0, 0.62), (0, 0, 0.68), 0.195, colour=STEEL_DARK, sides=10, caps=False, inside=True)
wbin.mesh.solid((-0.20, -0.20, 0), (0.20, 0.20, 0.68))
wbin.occupies((-0.20, -0.20, 0), (0.20, 0.20, 0.68))
wbin.mesh.make()

# ---------------------------------------------------------------------------------------------------- north wall: payphone & waiting bench
# Brushed-steel acoustic payphone booth hood flush against north wall (local y <= 0 -> inside room!)
ph = sets.Set(p, 'payphone', (-8.55, Y1, F), 270, 45)
pm = ph.mesh
pm.box((-0.34, -0.34, 0.96), (0.34, -0.02, 1.88), STEEL, (164, 170, 174))
pm.box((-0.36, -0.36, 0.92), (0.36, -0.02, 0.96), STEEL, STEEL_DARK)
pm.box((-0.34, -0.38, 1.88), (0.34, -0.02, 2.12), PAINT, NAVY,
       faces={'y': dict(texture='bb_phone', colour=(255, 255, 255), fit=True)})
# Metal coin-op phone body & cord inside hood (visible on customer face -y)
pm.box((-0.14, -0.18, 1.18), (0.14, -0.04, 1.62), STEEL, (46, 50, 54))
pm.box((-0.09, -0.20, 1.38), (0.09, -0.18, 1.50), STEEL, (196, 200, 204))
pm.box((-0.18, -0.15, 1.24), (-0.12, -0.08, 1.52), STEEL, (28, 30, 32))
pm.solid((-0.36, -0.38, 0), (0.36, -0.02, 2.12))
ph.occupies((-0.36, -0.38, 0), (0.36, -0.02, 2.14))
pm.make()

# North waiting bench facing south into the room (clear of Sprunk machine free space and payphone!)
bench(-6.85, Y1 - 0.14, 270, length=1.80, seed=50)

# Sunlit potted plant in the NW corner beside the window (catches daylight, zero obstruction)
prop(2253, -9.55, 3.80, 0)

# ---------------------------------------------------------------------------------------------------- west wall: sunlit bench under window
# Bench backrest is 0.92 m high — sits 0.33 m BELOW the window sill (1.25 m above floor)!
bench(X0 + 0.14, 2.38, 0, length=1.80, seed=51)

# ---------------------------------------------------------------------------------------------------- south wall: bench, suitcases, side table
bench(-8.00, Y0 + 0.14, 90, length=2.05, seed=52)

# Vintage stacked suitcases in the SW corner
lug = sets.Set(p, 'suitcases', (-9.52, -4.08, F), 45, 53)
lgm = lug.mesh
lgm.box((-0.30, -0.22, 0.0), (0.30, 0.22, 0.24), CASE_T, (255, 255, 255), fit=True)
lgm.box((-0.24, -0.17, 0.24), (0.24, 0.17, 0.44), CASE_T, (186, 206, 178), fit=True)
lgm.box((-0.07, -0.04, 0.44), (0.07, 0.04, 0.49), PAINT, WALNUT)
lgm.solid((-0.30, -0.22, 0), (0.30, 0.22, 0.49))
lug.occupies((-0.30, -0.22, 0), (0.30, 0.22, 0.50))
lgm.make()

# Small oak reading/coffee table in front of the south bench (generous 0.92 m legroom from bench front!)
rtbl = sets.Set(p, 'reading table', (-8.00, -2.92, F), 90, 54)
rm = rtbl.mesh
rm.box((-0.44, -0.28, 0.46), (0.44, 0.28, 0.50), OAK_T, (218, 190, 152))
for lx in (-0.39, 0.34):
    for ly in (-0.23, 0.18):
        rm.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.46), PAINT, WALNUT)
# Magazines on the table
rm.box((-0.34, -0.14, 0.50), (-0.08, 0.14, 0.52), MAG_T, (255, 255, 255), fit=True)
rm.box((-0.18, -0.06, 0.52), (0.08, 0.18, 0.538), MAG_T, (236, 224, 212), fit=True)
rm.solid((-0.44, -0.28, 0), (0.44, 0.28, 0.50))
rtbl.occupies((-0.44, -0.28, 0), (0.44, 0.28, 0.65))
rm.make()
sets.cup(p, (-7.76, -2.94, F + 0.50), 90, (242, 238, 228), seed=55)

# Free timetable brochure rack against west wall south of door (clear of door swing!)
rack = sets.Set(p, 'brochure rack', (X0 + 0.14, -2.65, F), 0, 56)
rkm = rack.mesh
rkm.box((-0.26, -0.10, 0.0), (0.26, 0.10, 0.88), OAK_T, (198, 162, 118))
rkm.box((-0.28, -0.12, 0.88), (0.28, 0.12, 1.16), PAINT, NAVY,
        faces={'y': dict(texture='bb_brochure', colour=(255, 255, 255), fit=True)})
for pz in (0.34, 0.62):
    rkm.box((-0.22, -0.13, pz), (0.22, -0.08, pz + 0.18), MAG_T, (255, 255, 255), fit=True)
rkm.solid((-0.28, -0.13, 0), (0.28, 0.12, 1.16))
rack.occupies((-0.28, -0.13, 0), (0.28, 0.12, 1.18))
rkm.make()

# ---------------------------------------------------------------------------------------------------- signs, map, clock, calendar, mat
hang(X1 - 0.005, -0.95, F + 2.74, 180, DEP_T, 1.92, 0.96, 'departures')
hang(X1 - 0.005, 1.95, F + 2.38, 180, 'bb_lockers', 1.32, 0.28, 'lockers_sign')
hang(X0 + 0.005, 0.52, F + 1.62, 0, 'bb_hours', 0.52, 0.52, 'hours')
hang(X0 + 0.005, -2.65, F + 1.72, 0, 'bb_fares', 0.54, 0.54, 'fares')
hang(-8.00, Y0 + 0.005, F + 1.78, 90, 'bb_notice', 0.54, 0.54, 'notice')
hang(-6.95, Y0 + 0.005, F + 1.78, 90, CAL_T, 0.54, 0.54, 'calendar')

# Round 3D analog station clock (no square white corners!)
clks = sets.Set(p, 'clock', (X1 - 0.01, 0.55, F + 2.74), 180, 58)
clkm = clks.mesh
clkm.rod((0, 0.0, 0), (0, -0.055, 0), 0.27, STEEL, STEEL_DARK, sides=20)
_r = 0.245
_pts, _uvs = [], []
for _k in range(20):
    _a = 2 * math.pi * _k / 20
    _pts.append((_r * math.cos(_a), -0.058, _r * math.sin(_a)))
    _uvs.append((0.5 + 0.48 * math.cos(_a), 0.5 - 0.48 * math.sin(_a)))
clkm.face(_pts, (0, -1, 0), CLOCK_T, uv=_uvs, light=1.05)
clkm.make()

sets.picture(p, (-6.85, Y1, F), 270, image=pictures.state_map((-600, -1400), (1400, 400), (512, 384)),
             width=1.28, height=0.92, z=1.90, mount=0.04, frame=WALNUT)
sets.picture(p, (-9.15, Y0, F), 90, image=pictures.photo(local(-18.0, -0.5, F + 2.2), local(8.0, -0.5, F + 1.6)),
             width=0.92, height=0.62, z=1.88, mount=0.035, frame=WALNUT)

mat_s = sets.Set(p, 'doormat', (0, 0, 0), 270, 60)
mat_s.mesh.face([(X0 + 0.04, DOOR_C - 0.56, F + 0.005), (X0 + 0.96, DOOR_C - 0.56, F + 0.005),
                 (X0 + 0.96, DOOR_C + 0.56, F + 0.005), (X0 + 0.04, DOOR_C + 0.56, F + 0.005)],
                (0, 0, 1), MAT_T, fit=True)
mat_s.mesh.make()

# 4 green enamel industrial dish pendant lamps echoing the exterior depot doors (clear of ribs, duct, and pipes)
sets.ceiling_lamps(p, (-7.00, -0.25, F), 270, H - F, rows=2, columns=2, spacing=(3.0, 4.0), style='dish', seed=12)

# ---------------------------------------------------------------------------------------------------- people (3 locals + customers)
CLERK = (-5.20, -0.48)
PAY = (-6.98, -0.48)
NODES = [
    (-11.80, DOOR_C), (-9.05, DOOR_C), (-7.90, DOOR_C), (-7.20, -0.48),
    (-7.20, 1.85), (-5.25, 2.00), (-5.25, 3.30), (-6.98, -0.48), (-8.10, 0.70),
]
LINKS = '1-2,2-3,3-4,4-8,3-9,9-5,5-6,6-7'
EXITS = [(-11.80, -14.20), (-11.80, 17.50)]
SPOTS = [(8, 270), (6, 270), (5, 90), (7, 270)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.35), *local(X1, Y1, H + 0.30))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.BusDepotBlueberry]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.BusDepotBlueberry]
Center=%s
Radius=45
PickRadius=30
Max=1
Interval=25,50
Clerk=196, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=8, %.0f
''' % (box, ANGLE % 360, node(-7.0, -0.25), *local(*CLERK, F + 1.0), turn(90), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(270))

# Seated traveler on the south bench (facing north = 0) + standing traveler reading lockers/board (facing east = 270)
CROWD = [
    (158, (-8.00, Y0 + 0.14 + 0.42), 0, 'PED, SEAT_idle'),
    (198, (-5.40, 1.32), 270, 'COP_AMBIENT, Copbrowse_loop'),
]
p.ini += '\n[Crowd.BusDepotBlueberry]\nRadius=45\nCenter=%s\n' % node(-7.0, -0.25) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(-13.5, DOOR_C, F + 0.4)
p.opening((OUT_W, DOOR[0], F), (X0, DOOR[1], DOOR[2]), axis=0)
p.opening((OUT_W, WIN_Y0, WIN_Z0), (X0, WIN_Y1, WIN_Z1), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'door inside': (-8.80, DOOR_C),
    'ticket counter': PAY,
    'behind counter': CLERK,
    'ticket window': (-7.00, -2.10),
    'lockers': (-5.10, 1.95),
    'vending': (-5.30, 3.35),
    'payphone': (-8.45, 3.25),
    'north bench': (-6.45, 3.15),
    'west bench': (-8.90, 2.45),
    'south bench': (-8.00, -3.65),
    'reading table': (-7.15, -2.92),
    'brochures': (-9.15, -2.65),
    'parcel shelves': (-4.70, -3.55),
}.items()}

EYES = [local(*q) for q in (
    (-8.80, DOOR_C, F + 1.65), (-7.20, -0.50, F + 1.65), (-7.20, 1.85, F + 1.65),
    (-7.20, -2.20, F + 1.65), (-8.50, 2.30, F + 1.65), (-5.20, 1.80, F + 1.65),
    (-5.20, -0.80, F + 1.65), (-5.20, -3.20, F + 1.65), (-6.60, 3.10, F + 1.65),
    (-8.60, -2.40, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-23.0, 2.2, F + 2.3), (-10.1, 0.9, F + 1.9), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-6.78, -0.25, F + 15.8), (-6.78, -0.22, F), (1280, 800), 54, cut=B.position[2] + H - 0.36)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-9.65, -0.95, F + 1.68), (-4.20, -1.05, F + 1.35), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-6.50, 3.65, F + 1.72), (-8.20, -3.90, F + 1.05), (1280, 800), 82)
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
