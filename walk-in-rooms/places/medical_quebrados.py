"""El Quebrados Medical Center: a 1992 rural desert health clinic inside des_nwmedcen.

Includes the recessed glass-and-aluminum clinic vestibule storefront replacing the painted doors and sidelights,
four real ground-floor windows matching des_whitewin1, a welcoming reception desk and waiting room, a prescription
dispensary visible through its pickup window, a patient restroom, an exam room with exam table, privacy curtain,
instrument cart, sink, and Snellen eye chart, and a doctor's office with desk, CRT PC, diploma, bookcase, and files.

Model numbers: 101480 to 101499.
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

p = Place('MedicalQuebrados', 'des_nwmedcen', (-1515, 2517), 101480, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of des_nwmedcen (aligned with world axes, angle = 0 deg):
# Main rectangle outer walls: x = -16.211..+11.031, y = -5.375..+4.008; porch projects to y = +6.039.
# Highest ground bump under the building is z = +0.080; porch landing is at z = +0.188.
F, H = 0.20, 3.10                  # cleanly 1.2 cm above concrete porch landing (0.188); 2.90 m ceiling below 3.156 eave
X0, X1 = -9.40, 4.00               # 13.40 m wide central clinic section
Y0, Y1 = -5.18, 3.82               # 9.00 m deep (full width between north & south outer walls)

# Partition wall centerlines and thickness
WALL_T = 0.12
P_Y_MID = -0.75                    # divides Waiting/Exam (north) from Pharmacy/Office (south)
P_X_PHARM = -4.60                  # east wall of Pharmacy
P_X_HALL_W = -1.80                 # east wall of Restroom / west edge of central hallway
P_Y_BATH_N = -2.40                 # north wall of Restroom (generous 1.9 m staff zone behind desk!)
P_X_HALL_E = -0.10                 # west wall of Exam Room & Doctor's Office

# Exact painted front storefront opening (des_creamshopwin + des_creamshopdoor + des_creamshopwin)
STORE_X0, STORE_X1 = -4.359, -0.906
STORE_Z0, STORE_Z1 = 0.188, 2.312
# Center single shop_narrow swinging door (0.95 x 2.10 m) with 0.89 x 2.07 clear opening
DOOR_C = -2.633
DOOR_X0, DOOR_X1 = DOOR_C - 0.445, DOOR_C + 0.445
DOOR_Z1 = F + 2.07                 # 2.27 m (leaves slim transom bar below 2.312 porch lintel)

# Exact painted ground-floor windows inside X0..X1 (des_whitewin1)
WIN_SILL, WIN_HEAD = 1.219, 2.773
NORTH_WINS = ((-8.188, -7.359), (1.883, 2.711))
SOUTH_WINS = ((-8.219, -7.391), (1.906, 2.742))
NORTH_GLASS_Y, SOUTH_GLASS_Y = 3.96, -5.32

# Interior doorways (0.89 x 2.07 clear openings for 0.95 x 2.10 swinging doors)
DOOR_PHARM = (-1.90, -1.01)        # in x = P_X_PHARM
DOOR_BATH = (-4.12, -3.23)         # in x = P_X_HALL_W
DOOR_EXAM = (0.60, 1.49)           # in x = P_X_HALL_E
DOOR_OFFICE = (-2.20, -1.31)       # in x = P_X_HALL_E

# Prescription pickup pass-through window in y = P_Y_MID
RX_X0, RX_X1 = -7.25, -5.45
RX_Z0, RX_Z1 = F + 0.95, F + 2.02

# ---------------------------------------------------------------------------------------------------- textures & signs
p.texture('gun_ceiling1128', like=('genintint711_1', 'gun_ceiling1128'))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='arialbd', cross=False):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 32))
    if cross:
        cx, cy = int(h * 0.52), h // 2
        arm, th = int(h * 0.28), int(h * 0.14)
        d.rectangle((cx - arm, cy - th // 2, cx + arm, cy + th // 2), fill=border or (240, 236, 224))
        d.rectangle((cx - th // 2, cy - arm, cx + th // 2, cy + arm), fill=border or (240, 236, 224))
    tx0 = int(h * 0.92) if cross else w / 2
    anchor_x = 'l' if cross else 'm'
    max_w = (w - tx0 - 16) if cross else 0.88 * w
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > max_w:
            s -= 1
        d.text((tx0, y * h), text, font=font(s, face), fill=colour, anchor=anchor_x + 'm')
    return p.texture(name, img)


# Palette echoing the real des_medcensgn01 roadside sign (deep clinic green & cream)
GREEN = (44, 84, 64)
GREEN_LIGHT = (196, 212, 200)
GREEN_DARK = (30, 58, 44)
CREAM = (240, 236, 224)
INK = (34, 38, 36)
OAK = (176, 134, 88)
OAK_DARK = (112, 78, 48)
TEAL = (68, 128, 122)
RUST = (156, 62, 52)
BLUE_MED = (62, 108, 146)
FRAME_ALU = (146, 152, 156)
VINYL_GREEN = (72, 114, 92)
STEEL = sets.STEEL

# Clean speckled cream & sage-grey clinic linoleum floor tile
tile = Image.new('RGB', (128, 128), (222, 222, 214))
dt = ImageDraw.Draw(tile)
dt.rectangle((0, 0, 63, 63), fill=(186, 198, 188))
dt.rectangle((64, 64, 127, 127), fill=(186, 198, 188))
for g in (0, 63, 64, 127):
    dt.line((0, g, 127, g), fill=(156, 162, 154))
    dt.line((g, 0, g, 127), fill=(156, 162, 154))
t_rng = np.random.RandomState(101)
t_arr = np.asarray(tile, float) + t_rng.normal(0, 4.5, (128, 128, 1))
FLOOR_T = p.texture('mq_floor', Image.fromarray(np.clip(t_arr, 0, 255).astype(np.uint8)), plain=True)

# Crisp white & seafoam ceramic tile for Restroom
btile = Image.new('RGB', (128, 128), (232, 238, 236))
db = ImageDraw.Draw(btile)
for r in range(4):
    for c in range(4):
        if (r + c) % 2 == 0:
            db.rectangle((c * 32 + 1, r * 32 + 1, c * 32 + 30, r * 32 + 30), fill=(198, 220, 214))
for g in range(0, 128, 32):
    db.line((0, g, 127, g), fill=(166, 182, 178), width=2)
    db.line((g, 0, g, 127), fill=(166, 182, 178), width=2)
BATH_T = p.texture('mq_bath', btile, plain=True)

# Warm plaster paint & subtle sage-grey wainscoting paint
wall_arr = np.random.RandomState(102).normal(238, 2.5, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('mq_paint', Image.fromarray(np.clip(wall_arr, 0, 255).astype(np.uint8)), plain=True)

# Honey-oak wood grain
o_rng = np.random.RandomState(103)
oak_arr = np.zeros((128, 128, 3), dtype=float)
oak_arr[:, :] = (176, 134, 88)
for x in range(0, 128, 16):
    oak_arr[:, x:x + 16] += o_rng.uniform(-9, 9)
    oak_arr[:, x:x + 1] -= 32
oak_arr += o_rng.normal(0, 3.5, (128, 128, 1))
OAK_T = p.texture('mq_oak', Image.fromarray(np.clip(oak_arr, 0, 255).astype(np.uint8)), plain=True)

# Dark charcoal ribbed entrance doormat
mat = Image.new('RGB', (64, 64), (54, 58, 56))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(36, 40, 38))
MAT_T = p.texture('mq_mat', mat, plain=True)

# Privacy curtain striped fabric
curt = Image.new('RGB', (64, 64), (218, 228, 218))
dc_ = ImageDraw.Draw(curt)
for x in range(0, 64, 16):
    dc_.rectangle((x, 0, x + 5, 63), fill=(164, 192, 174))
CURT_T = p.texture('mq_curtain', curt, plain=True)

# Snellen Eye Chart
eye = Image.new('RGB', (256, 256), (246, 246, 242))
de = ImageDraw.Draw(eye)
de.rectangle((4, 4, 251, 251), outline=(72, 76, 74), width=3)
rows_eye = [
    (34, 'E', 58),
    (78, 'F  P', 38),
    (110, 'T  O  Z', 28),
    (138, 'L  P  E  D', 22),
    (162, 'P  E  C  F  D', 17),
    (183, 'E D F C Z P', 14),
    (201, 'F E L O P Z D', 12),
    (217, 'D E F P O T E C', 10),
]
for y, txt, sz in rows_eye:
    de.text((128, y), txt, font=font(sz, 'arialbd'), fill=(20, 22, 22), anchor='mm')
de.rectangle((28, 149, 228, 153), fill=(48, 134, 72))
de.rectangle((28, 191, 228, 194), fill=(178, 52, 46))
de.text((128, 236), '20 / 20  LINE  8', font=font(12, 'arialbd'), fill=(84, 88, 86), anchor='mm')
EYE_T = p.texture('mq_eye', eye)

# Medical School Diploma
dip = Image.new('RGB', (512, 256), (244, 238, 220))
dd = ImageDraw.Draw(dip)
dd.rectangle((10, 10, 501, 245), outline=OAK_DARK, width=6)
dd.rectangle((20, 20, 491, 235), outline=GREEN, width=2)
dd.text((256, 54), 'UNIVERSITY OF SAN FIERRO', font=font(24, 'georgiab'), fill=GREEN_DARK, anchor='mm')
dd.text((256, 84), 'SCHOOL OF MEDICINE', font=font(16, 'arialbd'), fill=INK, anchor='mm')
dd.text((256, 122), 'Doctor of Medicine', font=font(28, 'georgiab'), fill=INK, anchor='mm')
dd.text((256, 158), 'HOWARD MORALES, M.D.', font=font(22, 'georgiab'), fill=GREEN, anchor='mm')
dd.line((96, 198, 216, 198), fill=INK, width=2)
dd.line((296, 198, 416, 198), fill=INK, width=2)
dd.text((156, 214), 'Dean of Faculty', font=font(12, 'arial'), fill=INK, anchor='mm')
dd.text((356, 214), 'June 1981', font=font(12, 'arial'), fill=INK, anchor='mm')
dd.ellipse((236, 184, 276, 224), fill=(168, 132, 52), outline=OAK_DARK, width=2)
DIP_T = p.texture('mq_diploma', dip)

# Waiting Room Bulletin Board (with our ONE small wholesome joke!)
brd = Image.new('RGB', (512, 256), (168, 134, 92))
dbr = ImageDraw.Draw(brd)
dbr.rectangle((0, 0, 511, 255), outline=OAK_DARK, width=10)
notes = [
    ((24, 22, 192, 122), (244, 240, 222), GREEN, 'FLU SHOTS', 'Tue & Thu  9-3\nNo appointment\nneeded.'),
    ((208, 20, 358, 126), (242, 244, 232), BLUE_MED, 'HEALTH TIP', 'Drink extra water\nin Bone County\nheat.'),
    ((374, 24, 488, 130), (248, 238, 196), RUST, 'HOURS', 'Mon-Fri 8-6\nSaturday 9-1\nSun Closed'),
    ((40, 140, 268, 234), (248, 246, 238), GREEN_DARK, 'REMINDER', 'Please do not read\nthe eye chart from\nthe parking lot.'),
    ((288, 144, 482, 232), (232, 242, 236), TEAL, 'PRESCRIPTIONS', 'Pickup window\nopen during\nclinic hours.'),
]
for (x0, y0, x1, y1), bg, hdr, title, body in notes:
    dbr.rectangle((x0, y0, x1, y1), fill=bg, outline=(120, 112, 98), width=2)
    dbr.rectangle((x0, y0, x1, y0 + 22), fill=hdr)
    dbr.text(((x0 + x1) / 2, y0 + 11), title, font=font(12, 'arialbd'), fill=CREAM, anchor='mm')
    for li, line in enumerate(body.split('\n')):
        dbr.text(((x0 + x1) / 2, y0 + 40 + li * 18), line, font=font(12, 'arialbd'), fill=INK, anchor='mm')
    dbr.ellipse(((x0 + x1) / 2 - 4, y0 + 2, (x0 + x1) / 2 + 4, y0 + 10), fill=RUST)
BOARD_T = p.texture('mq_board', brd)

# Desert Hydration Health Poster
hyd = Image.new('RGB', (256, 256), (234, 242, 238))
dh = ImageDraw.Draw(hyd)
dh.rectangle((0, 0, 255, 58), fill=TEAL)
dh.text((128, 22), 'BEAT THE HEAT', font=font(22, 'arialbd'), fill=CREAM, anchor='mm')
dh.text((128, 44), 'BONE COUNTY HEALTH', font=font(12, 'arialbd'), fill=(224, 242, 238), anchor='mm')
dh.ellipse((94, 74, 162, 142), fill=(238, 198, 72), outline=(210, 152, 42), width=3)
dh.polygon([(106, 158), (150, 158), (142, 214), (114, 214)], fill=(116, 178, 212), outline=BLUE_MED, width=3)
dh.text((128, 234), 'Drink 8 Glasses Daily', font=font(15, 'arialbd'), fill=GREEN_DARK, anchor='mm')
dh.rectangle((3, 3, 252, 252), outline=GREEN_DARK, width=4)
HYD_T = p.texture('mq_hyd', hyd)

# October 1992 Clinic Calendar
cal = Image.new('RGB', (256, 256), (244, 242, 234))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 70), fill=GREEN)
dc.text((128, 28), 'EL QUEBRADOS', font=font(20, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 54), 'OCTOBER 1992', font=font(16, 'arialbd'), fill=GREEN_LIGHT, anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 90), ch, font=font(14, 'arialbd'), fill=RUST if i == 0 else GREEN, anchor='mm')
dc.line((10, 102, 246, 102), fill=(176, 182, 174), width=2)
# October 1992 started on Thursday (index 4)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 4:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 118 + r * 22
        if day in (13, 20):
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=TEAL, width=2)
        dc.text((x, y), str(day), font=font(13, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=OAK_DARK, width=4)
CAL_T = p.texture('mq_calendar', cal)

# Signage
sign('mq_ext_sign', (512, 128), GREEN, [
    (0.36, 'EL QUEBRADOS', .28, CREAM),
    (0.72, 'MEDICAL CENTER', .26, GREEN_LIGHT),
], border=CREAM, face='arialbd', cross=True)
sign('mq_checkin', (512, 128), GREEN, [(0.5, 'CHECK IN  -  RECEPTION', .38, CREAM)], border=CREAM, cross=True)
sign('mq_rx_sign', (512, 128), TEAL, [(0.5, 'DISPENSARY  &  RX', .40, CREAM)], border=CREAM, cross=True)
sign('mq_hours', (256, 256), CREAM, [
    (0.16, 'CLINIC HOURS', .16, GREEN),
    (0.39, 'Mon - Fri  8 - 6', .11, INK),
    (0.55, 'Saturday  9 - 1', .11, INK),
    (0.71, 'Sunday  Closed', .10, RUST),
    (0.87, 'Walk-ins Welcome', .09, TEAL),
], border=GREEN)
sign('mq_pl_bath', (256, 64), GREEN, [(0.5, 'RESTROOM', .46, CREAM)], border=CREAM)
sign('mq_pl_exam', (256, 64), GREEN, [(0.5, 'EXAM ROOM 1', .42, CREAM)], border=CREAM)
sign('mq_pl_doc', (256, 64), GREEN, [(0.5, 'DR. MORALES', .42, CREAM)], border=CREAM)
sign('mq_clock', (128, 128), CREAM, [(0.22, '12', .18, INK), (0.78, '6', .18, INK), (0.5, '9         3', .16, INK)], border=GREEN_DARK)

# Add hands to clock texture
clk_img = txd.decode(txd.own[p.archive]['mq_clock']).convert('RGB')
dclk = ImageDraw.Draw(clk_img)
dclk.ellipse((8, 8, 119, 119), outline=GREEN_DARK, width=6)
dclk.line((64, 64, 64, 30), fill=INK, width=4)
dclk.line((64, 64, 88, 52), fill=INK, width=3)
dclk.line((64, 64, 48, 88), fill=RUST, width=2)
dclk.ellipse((59, 59, 69, 69), fill=GREEN_DARK)
p.texture('mq_clock', clk_img)

# ---------------------------------------------------------------------------------------------------- room shell & partitions
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=(), wainscot=(188, 202, 192), upper=(242, 238, 226), dado=GREEN_DARK, tile_lower=None):
    bands = ((F, F + 1.04, tile_lower or PAINT, 0.8 if tile_lower else 1.0, (255, 255, 255) if tile_lower else wainscot),
             (F + 1.04, H, PAINT, 1.0, upper))
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for low, high, texture, tile_sz, colour in bands:
        for u0, u1 in zip(cuts, cuts[1:]):
            gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
            z = low
            for g0, g1 in gaps + [(high, high)]:
                z1 = min(g0, high)
                if z1 - z > 0.005:
                    pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                    m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, texture, colour, tile_sz)
                z = max(z, g1)
    # Dado rail, forest-green skirting, and cream cornice
    for z0, z1, col, thick in ((F + 1.02, F + 1.07, dado, 0.02), (F, F + 0.10, GREEN_DARK, 0.018), (H - 0.07, H, (226, 226, 216), 0.022)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PAINT, col)


def solid_wall(axis, at, a0, a1, out, holes=(), thick=0.08):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + thick * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


def partition(axis, center, a0, a1, holes=(), neg_bath=False, pos_bath=False):
    """Two-sided interior wall with solid collision and clean door/window reveal jams."""
    lo_f, hi_f = center - WALL_T / 2, center + WALL_T / 2
    wall(axis, lo_f, a0, a1, -1, holes, tile_lower=BATH_T if neg_bath else None,
         wainscot=(198, 220, 214) if neg_bath else (188, 202, 192))
    wall(axis, hi_f, a0, a1, 1, holes, tile_lower=BATH_T if pos_bath else None,
         wainscot=(198, 220, 214) if pos_bath else (188, 202, 192))
    solid_wall(axis, lo_f, a0, a1, 1, holes, thick=WALL_T)
    # Trim jambs around every opening in the partition
    for u0, u1, z0, z1 in holes:
        if axis == 0:
            m.box((lo_f, u0 - 0.02, z0), (hi_f, u0, z1), OAK_T, (226, 206, 178))
            m.box((lo_f, u1, z0), (hi_f, u1 + 0.02, z1), OAK_T, (226, 206, 178))
            m.box((lo_f, u0 - 0.02, z1), (hi_f, u1 + 0.02, z1 + 0.03), OAK_T, (226, 206, 178))
            if z0 > F + 0.05:
                m.box((lo_f - 0.06, u0 - 0.04, z0 - 0.04), (hi_f + 0.06, u1 + 0.04, z0), OAK_T, (232, 212, 184))
        else:
            m.box((u0 - 0.02, lo_f, z0), (u0, hi_f, z1), OAK_T, (226, 206, 178))
            m.box((u1, lo_f, z0), (u1 + 0.02, hi_f, z1), OAK_T, (226, 206, 178))
            m.box((u0 - 0.02, lo_f, z1), (u1 + 0.02, hi_f, z1 + 0.03), OAK_T, (226, 206, 178))
            if z0 > F + 0.05:
                m.box((u0 - 0.04, lo_f - 0.06, z0 - 0.04), (u1 + 0.04, hi_f + 0.06, z0), OAK_T, (232, 212, 184))


# Non-overlapping floors tiling the entire clinic (zero z-fighting, zero slits!)
flat(X0, Y0, P_X_PHARM, P_Y_BATH_N, F, True, FLOOR_T, 0.90)              # pharmacy
flat(P_X_PHARM, Y0, P_X_HALL_W, P_Y_BATH_N, F, True, BATH_T, 0.75)       # restroom ceramic tile
flat(X0, P_Y_BATH_N, P_X_HALL_W, Y1, F, True, FLOOR_T, 0.90)             # waiting + reception back area
flat(P_X_HALL_W, Y0, X1, Y1, F, True, FLOOR_T, 0.90)                     # hallway + exam + doctor office
# Vestibule threshold cleanly raised 2.4 cm above porch concrete landing (0.188) to avoid coplanar face!
flat(STORE_X0, Y1, STORE_X1, 4.135, F + 0.012, True, FLOOR_T, 0.90)
# Acoustic tile ceiling
flat(X0, Y0, X1, Y1, H, False, 'gun_ceiling1128', 1.25, light=1.16)
# Solid floor slab slightly wider than interior walls
m.solid((X0 - 0.15, Y0 - 0.15, F - 0.12), (X1 + 0.15, Y1 + 0.34, F))

# Outer walls
north_holes = [(STORE_X0, STORE_X1, F, STORE_Z1)] + [(a, b, WIN_SILL, WIN_HEAD) for a, b in NORTH_WINS]
south_holes = [(a, b, WIN_SILL, WIN_HEAD) for a, b in SOUTH_WINS]
wall(1, Y1, X0, X1, -1, north_holes)
wall(1, Y0, X0, X1, 1, south_holes)
wall(0, X0, Y0, Y1, 1)
wall(0, X1, Y0, Y1, -1)
solid_wall(1, Y1, X0, X1, 1, north_holes)
solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(0, X0, Y0, Y1, -1)
solid_wall(0, X1, Y0, Y1, 1)

# Interior partition walls (endpoints overlap by WALL_T/2 so corners are airtight!)
partition(1, P_Y_MID, X0, P_X_PHARM + WALL_T / 2, holes=[(RX_X0, RX_X1, RX_Z0, RX_Z1)])  # pharmacy front w/ Rx window
partition(0, P_X_PHARM, Y0, P_Y_MID + WALL_T / 2, holes=[(DOOR_PHARM[0], DOOR_PHARM[1], F, F + 2.07)])  # pharmacy east wall
partition(1, P_Y_BATH_N, P_X_PHARM - WALL_T / 2, P_X_HALL_W + WALL_T / 2, neg_bath=True)  # restroom north wall
partition(0, P_X_HALL_W, Y0, P_Y_BATH_N + WALL_T / 2, holes=[(DOOR_BATH[0], DOOR_BATH[1], F, F + 2.07)], neg_bath=True)  # restroom east wall
partition(0, P_X_HALL_E, Y0, Y1, holes=[(DOOR_OFFICE[0], DOOR_OFFICE[1], F, F + 2.07),
                                         (DOOR_EXAM[0], DOOR_EXAM[1], F, F + 2.07)])      # hallway east wall
partition(1, P_Y_MID, P_X_HALL_E - WALL_T / 2, X1)                                        # exam / doctor's office divider

m.make()

# ---------------------------------------------------------------------------------------------------- windows, storefront & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(a0, a1, z0, z1, pane_y, inner_y, out_sign):
    """Cream-framed window matching des_whitewin1 with interior sill and slim mid-mullion."""
    def box(u0, u1, w0, w1, deep=0.04, at=pane_y, col=CREAM):
        frames.mesh.box((u0, at - deep, w0), (u1, at + deep, w1), PAINT, col)

    box(a0, a1, z0, z0 + 0.05)
    box(a0, a1, z1 - 0.05, z1)
    box(a0, a1, (z0 + z1) / 2 - 0.025, (z0 + z1) / 2 + 0.025)
    box(a0, a0 + 0.05, z0, z1)
    box(a1 - 0.05, a1, z0, z1)
    box((a0 + a1) / 2 - 0.018, (a0 + a1) / 2 + 0.018, z0, z1, deep=0.025)
    # Interior raised oak windowsill + subtle top blind valence
    s0, s1 = sorted((inner_y, inner_y - 0.07 * out_sign))
    frames.mesh.box((a0 - 0.05, s0, z0 - 0.04), (a1 + 0.05, s1, z0 + 0.005), OAK_T, (232, 212, 182))
    b0, b1 = sorted((inner_y, inner_y - 0.09 * out_sign))
    frames.mesh.box((a0 - 0.03, b0, z1 - 0.20), (a1 + 0.03, b1, z1 + 0.03), PAINT, (234, 232, 224))
    # Clear glass pane
    q = [(a0, pane_y, z0), (a1, pane_y, z0), (a1, pane_y, z1), (a0, pane_y, z1)]
    glass.mesh.face(q, (0, -out_sign, 0), 'a51_glass', (214, 226, 230), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((a0, pane_y - 0.02, z0), (a1, pane_y + 0.02, z1))


for a, b in NORTH_WINS:
    build_window(a, b, WIN_SILL, WIN_HEAD, NORTH_GLASS_Y, Y1, 1)
for a, b in SOUTH_WINS:
    build_window(a, b, WIN_SILL, WIN_HEAD, SOUTH_GLASS_Y, Y0, -1)

# Recessed clinic glass-and-aluminum front storefront (x = -4.359..-0.906, y = 4.02, z = 0.20..2.312)
SF_Y = 4.02
# Outer perimeter jambs and reveal lining (inset cleanly inside cut faces to avoid coplanar z-fighting)
frames.mesh.box((STORE_X0 + 0.008, Y1 + 0.015, F + 0.004), (STORE_X0 + 0.055, 4.130, STORE_Z1 - 0.008), PAINT, FRAME_ALU, skip='z')
frames.mesh.box((STORE_X1 - 0.055, Y1 + 0.015, F + 0.004), (STORE_X1 - 0.008, 4.130, STORE_Z1 - 0.008), PAINT, FRAME_ALU, skip='z')
frames.mesh.box((STORE_X0 + 0.008, Y1 + 0.015, STORE_Z1 - 0.052), (STORE_X1 - 0.008, 4.130, STORE_Z1 - 0.008), PAINT, FRAME_ALU)
# Vertical aluminum mullions framing the center swinging door (leaving exact 0.89 m clear opening DOOR_X0..DOOR_X1)
for mx0, mx1 in ((DOOR_X0 - 0.055, DOOR_X0), (DOOR_X1, DOOR_X1 + 0.055), (-3.58, -3.53), (-1.73, -1.68)):
    frames.mesh.box((mx0, SF_Y - 0.04, F + 0.004), (mx1, SF_Y + 0.04, STORE_Z1 - 0.008), PAINT, FRAME_ALU, skip='z')
# Low anodized kickplate panels under the sidelights (matches des_creamshopwin bottom rail!)
for sx0, sx1 in ((STORE_X0 + 0.055, DOOR_X0 - 0.055), (DOOR_X1 + 0.055, STORE_X1 - 0.055)):
    frames.mesh.box((sx0, SF_Y - 0.03, F + 0.004), (sx1, SF_Y + 0.03, F + 0.24), PAINT, FRAME_ALU, solid=True, skip='z')
    glass.mesh.face([(sx0, SF_Y, F + 0.24), (sx1, SF_Y, F + 0.24), (sx1, SF_Y, STORE_Z1 - 0.052), (sx0, SF_Y, STORE_Z1 - 0.052)],
                    (0, -1, 0), 'a51_glass', (214, 226, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((sx0, SF_Y - 0.02, F + 0.24), (sx1, SF_Y + 0.02, STORE_Z1 - 0.052))

# Clinic hours plaque mounted cleanly on the left fixed glass sidelight
frames.mesh.box((-4.10, SF_Y - 0.05, 1.38), (-3.64, SF_Y - 0.025, 1.84), PAINT, GREEN_DARK,
                faces={'Y': dict(texture='mq_hours', colour=(255, 255, 255), fit=True),
                       'y': dict(texture='mq_hours', colour=(255, 255, 255), fit=True)})

# Oak pass-through counter sill for the prescription window (facing Waiting Room)
frames.mesh.box((RX_X0 - 0.06, P_Y_MID - 0.20, RX_Z0 - 0.04), (RX_X1 + 0.06, P_Y_MID + 0.22, RX_Z0 + 0.01), OAK_T, (226, 200, 166), solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging doors (all >= 80 deg both sides, zero clashes!)
front_door = p.door('shop_narrow', (DOOR_C - 0.475, SF_Y, F), 0)
pharm_door = p.door('panel', (P_X_PHARM, DOOR_PHARM[0] - 0.03, F), 90)
bath_door = p.door('panel', (P_X_HALL_W, DOOR_BATH[0] - 0.03, F), 90)
exam_door = p.door('panel', (P_X_HALL_E, DOOR_EXAM[0] - 0.03, F), 90)
office_door = p.door('office', (P_X_HALL_E, DOOR_OFFICE[0] - 0.03, F), 90)

# Exterior clinic sign mounted cleanly on the front porch gable wall above the opening (y = 6.04)
# Front faces NORTH (+y): standing north looking south, left is +x (u=0) and right is -x (u=1)
_sw, _sh, _sd = 2.40, 0.60, 0.04
_sv = np.array([
    [-_sw / 2, 0.025, 2.35], [_sw / 2, 0.025, 2.35], [_sw / 2, 0.025, 2.35 + _sh], [-_sw / 2, 0.025, 2.35 + _sh],
    [_sw / 2, 0.025 + _sd, 2.35], [-_sw / 2, 0.025 + _sd, 2.35], [-_sw / 2, 0.025 + _sd, 2.35 + _sh], [_sw / 2, 0.025 + _sd, 2.35 + _sh],
], float)
_st = np.array([[4, 5, 6], [4, 6, 7], [0, 3, 2], [0, 2, 1], [0, 5, 6], [0, 6, 3], [1, 2, 7], [1, 7, 4], [3, 6, 7], [3, 7, 2], [0, 1, 4], [0, 4, 5]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[0, -1, 0]] * 4 + [[0, 1, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('mq_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT, (*GREEN_DARK, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (-2.55, 6.04, 0.0))

# ---------------------------------------------------------------------------------------------------- cut des_nwmedcen
parts = []
ROOM = ((X0 - 0.02, Y0 - 0.02, 0.02), (X1 + 0.02, Y1 + 0.02, 3.08))
vis_holes = [
    ((STORE_X0, Y1 - 0.01, STORE_Z0), (STORE_X1, 4.16, STORE_Z1)),
]
vis_holes += [((a, Y1 - 0.01, WIN_SILL), (b, 4.04, WIN_HEAD)) for a, b in NORTH_WINS]
vis_holes += [((a, -5.40, WIN_SILL), (b, Y0 + 0.01, WIN_HEAD)) for a, b in SOUTH_WINS]

col_holes = [
    ((STORE_X0, Y1 - 0.01, STORE_Z0 - 0.02), (STORE_X1, 4.22, STORE_Z1 + 0.02)),
]
col_holes += [((a, Y1 - 0.01, WIN_SILL), (b, 4.10, WIN_HEAD)) for a, b in NORTH_WINS]
col_holes += [((a, -5.46, WIN_SILL), (b, Y0 + 0.01, WIN_HEAD)) for a, b in SOUTH_WINS]

for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Clean siding reveal frames around the cut windows & storefront
SIDING_UV = 0.35
parts.append(cut.frame((STORE_X0, Y1, STORE_Z0), (STORE_X1, 4.141, STORE_Z1), 1, 'des_greyslats', uv=SIDING_UV))
for a, b in NORTH_WINS:
    parts.append(cut.frame((a, Y1, WIN_SILL), (b, 4.008, WIN_HEAD), 1, 'des_greyslats', uv=SIDING_UV))
for a, b in SOUTH_WINS:
    parts.append(cut.frame((a, -5.375, WIN_SILL), (b, Y0, WIN_HEAD), 1, 'des_greyslats', uv=SIDING_UV))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- helpers
# Collect collision boxes for game props that have zero collision of their own (like 1721 est_chair1)
# into a single non-empty mesh so sets.Mesh.make() never drops them!
prop_col = sets.Set(p, 'prop col', (0, 0, 0), 270, 99)


def prop(number, x, y, facing, z=F, collide=True, spin=0, force_solid=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin)
    if collide:
        w, d, h = thing.size
        s.occupies((-w / 2, -d / 2, 0), (w / 2, d / 2, h))
        if force_solid or number in (1721, 1806) or thing.collision is None or not (len(thing.collision.boxes) or len(thing.collision.t) or len(thing.collision.spheres)):
            pts = np.vstack([pt.v for pt in thing.parts])
            wp = B.local(thing.world(pts))
            lo, hi = wp.min(0), wp.max(0)
            if number in (1721, 1806):
                lo[:2] += 0.05
                hi[:2] -= 0.05
            prop_col.mesh.solid(lo, hi)
    return thing


def hang(x, y, z, facing, texture, width, height, name, frame=None):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 12)
    q = [(-width / 2, -0.02, z - F - height / 2), (width / 2, -0.02, z - F - height / 2),
         (width / 2, -0.02, z - F + height / 2), (-width / 2, -0.02, z - F + height / 2)]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    if frame:
        s.mesh.box((-width / 2 - 0.025, -0.018, z - F - height / 2 - 0.025), (width / 2 + 0.025, -0.002, z - F + height / 2 + 0.025),
                   PAINT, frame, skip='y')
    s.mesh.make()


# ---------------------------------------------------------------------------------------------------- 1. WAITING ROOM & RECEPTION LOBBY
# Reception desk: front faces NORTH (+y, toward front door), clerk sits behind it on south side (-y)
# Width 2.28 m spanning x = -4.58 to -2.30, centered at (-3.44, 0.25) — keeps direct clear way to Pharmacy door!
DESK_X, DESK_Y = -3.44, 0.25
ds = sets.Set(p, 'reception desk', (DESK_X, DESK_Y, F), 90, 10)
dm = ds.mesh
dm.box((-1.14, -0.34, 0.0), (1.14, 0.34, 0.88), PAINT, GREEN)                      # clinic green front carcass
dm.box((-1.14, -0.35, 0.0), (1.14, -0.33, 0.10), PAINT, GREEN_DARK)                # kickplate
for u in (-0.72, 0.0, 0.72):
    dm.box((u - 0.29, -0.355, 0.16), (u + 0.29, -0.335, 0.78), PAINT, (54, 98, 76))
dm.box((-1.16, -0.39, 0.88), (1.16, 0.38, 0.93), OAK_T, (230, 204, 168))           # warm oak desk counter
# Low raised check-in shelf along the patient front side (leaves clear view of nurse/receptionist)
dm.box((-0.88, -0.40, 0.93), (0.88, -0.14, 1.07), PAINT, GREEN)
dm.box((-0.92, -0.44, 1.07), (0.92, -0.10, 1.11), OAK_T, (236, 212, 176))
# Clipboard & sign-in sheet + brass desk bell + pen holder
dm.box((-0.58, -0.36, 1.11), (-0.32, -0.14, 1.125), PAINT, OAK_DARK)
dm.box((-0.55, -0.34, 1.125), (-0.35, -0.16, 1.132), PAINT, (244, 242, 236))
dm.rod((0.60, -0.26, 1.11), (0.60, -0.26, 1.16), 0.045, STEEL, (212, 180, 92), sides=10)
dm.rod((0.40, -0.26, 1.11), (0.40, -0.26, 1.19), 0.032, PAINT, GREEN_DARK, sides=8)
# Patient chart folders & inbox tray on clerk side
dm.box((0.18, -0.02, 0.93), (0.58, 0.24, 0.96), STEEL, (98, 104, 108))
dm.box((0.20, 0.0, 0.96), (0.56, 0.22, 1.01), PAINT, (238, 234, 216))
# Solid left/right pedestals + slim top so clerk has real knee space under desk!
dm.solid((-1.15, -0.38, 0), (-0.50, 0.36, 0.93))
dm.solid((0.50, -0.38, 0), (1.15, 0.36, 0.93))
dm.solid((-1.15, -0.38, 0.85), (1.15, 0.36, 0.93))
ds.occupies((-1.15, -0.38, 0), (1.15, 0.36, 1.12))
ds.mesh.make()

# CRT PC on desk (2190 front screen is -y; facing 270 puts screen toward SOUTH -y clerk!)
prop(2190, DESK_X + 0.56, DESK_Y + 0.06, 270, z=F + 0.93, collide=False)
sets.telephone(p, (DESK_X - 0.68, DESK_Y - 0.12, F + 0.93), 270, colour=(54, 72, 64), seed=12)
sets.cup(p, (DESK_X - 0.34, DESK_Y - 0.18, F + 0.93), 270, (240, 236, 224), mug=True, seed=14)
# Receptionist swivel chair (1806 front is +y -> spin=180 aligns front to facing 90 = +y NORTH!)
prop(1806, DESK_X, DESK_Y - 0.72, 90, spin=180)

# Low side stub connecting west end of Reception Desk to Pharmacy wall (keeps staff zone neat)
stub = sets.Set(p, 'desk divider', (-4.60, 0.25, F), 90, 15)
stub.mesh.box((-0.06, -0.34, 0.0), (0.06, 0.34, 0.93), PAINT, GREEN_DARK, solid=True)
stub.mesh.make()

# Waiting Room seating: 3 steel chairs along WEST wall (1721 front is +y -> spin=180, facing 0 = +x EAST!)
for i, wy in enumerate((2.55, 1.75, 0.95)):
    prop(1721, -9.02, wy, 0, spin=180)

# 2 waiting chairs south of waiting room west of Rx window (facing 90 = +y NORTH!)
prop(1721, -8.50, -0.35, 90, spin=180)
prop(1721, -7.75, -0.35, 90, spin=180)

# Oak coffee / magazine table in the middle of the waiting area (clear view of NW window & reception!)
wt = sets.Set(p, 'waiting table', (-7.25, 1.75, F), 270, 20)
wtm = wt.mesh
wtm.box((-0.44, -0.68, 0.44), (0.44, 0.68, 0.48), OAK_T, (226, 202, 168))
for lx in (-0.38, 0.34):
    for ly in (-0.62, 0.58):
        wtm.box((lx, ly, 0.0), (lx + 0.04, ly + 0.04, 0.44), STEEL, (68, 72, 74))
# Neat stack of 1992 magazines & clinic brochure fan
wtm.box((-0.24, -0.40, 0.48), (0.12, -0.10, 0.505), PAINT, (72, 122, 152))
wtm.box((-0.18, -0.34, 0.505), (0.16, -0.04, 0.525), PAINT, (218, 174, 88))
wtm.box((-0.16, 0.14, 0.48), (0.20, 0.44, 0.50), PAINT, (186, 86, 68))
wtm.solid((-0.44, -0.68, 0), (0.44, 0.68, 0.52))
wt.occupies((-0.44, -0.68, 0), (0.44, 0.68, 0.56))
wtm.make()

# Water cooler, potted plants, and folded wheelchair tucked cleanly beside the entrance
prop(2002, -5.85, 3.48, 270)       # water cooler near NW waiting area (clear of NW window & plant!)
prop(2001, -4.82, 3.22, 0)         # tall potted office plant flanking storefront sidelight
prop(2253, -9.00, 3.40, 0)         # potted plant in NW corner
prop(1369, -0.82, 3.25, 180, z=F + 0.62)  # clinic wheelchair ready near entrance (east corner)

# Lobby signs & wall art
hang(DESK_X, P_Y_BATH_N + WALL_T / 2 + 0.01, 2.38, 90, 'mq_checkin', 1.92, 0.48, 'checkin_top', frame=GREEN_DARK)
hang(-6.35, P_Y_MID + WALL_T / 2 + 0.01, 2.48, 90, 'mq_rx_sign', 1.60, 0.40, 'rx_top', frame=GREEN_DARK)
hang(X0 + 0.02, 1.75, 1.85, 0, BOARD_T, 1.56, 0.78, 'bulletin', frame=OAK_DARK)
hang(-6.15, Y1 - 0.02, 1.82, 270, HYD_T, 0.68, 0.68, 'hydrate', frame=GREEN_DARK)
hang(DESK_X, 3.80, 2.66, 270, 'mq_clock', 0.38, 0.38, 'lobby_clock')
sets.picture(p, (-0.16, 2.55, F), 180, image=pictures.state_map((-1900, 2000), (-400, 3000), (512, 384)),
             width=0.96, height=0.72, z=1.80, mount=0.03, frame=OAK_DARK)

# Entrance doormat inside the front door
mats = sets.Set(p, 'doormat', (0, 0, 0), 270, 25)
mats.mesh.face([(DOOR_C - 0.72, 2.95, F + 0.005), (DOOR_C + 0.72, 2.95, F + 0.005),
                (DOOR_C + 0.72, 3.74, F + 0.005), (DOOR_C - 0.72, 3.74, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# Filing cabinet behind reception desk against restroom north wall (leaves wide staff corridor!)
prop(2007, -2.55, P_Y_BATH_N + WALL_T / 2 + 0.28, 90)  # wide filing cabinet facing +y north toward receptionist

# ---------------------------------------------------------------------------------------------------- 2. PHARMACY / DISPENSARY (SW)
# Medicine shelving along the WEST wall (x = -9.40, facing +x east into pharmacy)
sets.shelves(p, (X0, -2.95, F), 0, units=3, levels=4, height=1.95, goods=('cleaning', 'paper', 'preserves'),
             frame=STEEL, colour=(188, 194, 196), seed=31)
# Second medicine shelf along the EAST wall south section (clear of door!)
sets.shelves(p, (P_X_PHARM - WALL_T / 2, -3.90, F), 180, units=2, levels=4, height=1.95, goods=('paper', 'soup', 'cleaning'),
             frame=STEEL, colour=(188, 194, 196), seed=32)

# Dispensary work counter cleanly INSIDE Pharmacy, clear of east door swing! (x = -7.54..-5.86, 1.26 m clear to door!)
rx = sets.Set(p, 'rx counter', (-6.70, P_Y_MID - WALL_T / 2, F), 270, 33)
rxm = rx.mesh
rxm.box((-0.82, -0.60, 0.0), (0.82, 0.0, 0.88), PAINT, (222, 228, 224))
rxm.box((-0.84, -0.64, 0.88), (0.84, 0.0, 0.93), OAK_T, (232, 206, 170))
# Medicine bottles & pill jars neatly lined on the Rx counter
for i, (bx, col, bh) in enumerate((
    (-0.66, (186, 118, 42), 0.14), (-0.52, (238, 240, 238), 0.12), (-0.38, (186, 118, 42), 0.11),
    (-0.22, (94, 148, 166), 0.16), (0.40, (186, 118, 42), 0.13), (0.54, (236, 234, 220), 0.15),
)):
    rxm.rod((bx, -0.24, 0.93), (bx, -0.24, 0.93 + bh), 0.036, PAINT, col, sides=8)
    rxm.rod((bx, -0.24, 0.93 + bh), (bx, -0.24, 0.93 + bh + 0.02), 0.032, PAINT, (244, 244, 240), sides=8)
# Compounding scale
rxm.box((0.0, -0.42, 0.93), (0.26, -0.16, 0.97), STEEL, (194, 198, 202))
rxm.rod((0.13, -0.29, 0.97), (0.13, -0.29, 1.01), 0.08, STEEL, (214, 218, 222), sides=10)
rxm.solid((-0.84, -0.64, 0), (0.84, 0.0, 0.93))
rx.occupies((-0.84, -0.64, 0), (0.84, 0.0, 1.12))
rxm.make()

# Small clinic supply refrigerator against south wall (clear of SW window -8.22..-7.39 and west shelves!)
fr = sets.Set(p, 'med fridge', (-6.35, Y0, F), 90, 35)
fr.mesh.box((-0.34, -0.62, 0.0), (0.34, -0.02, 1.48), PAINT, (232, 238, 236), solid=True)
fr.mesh.box((-0.32, -0.635, 0.92), (0.32, -0.615, 1.44), PAINT, (242, 246, 244))
fr.mesh.box((-0.32, -0.635, 0.08), (0.32, -0.615, 0.89), PAINT, (242, 246, 244))
fr.mesh.box((0.22, -0.66, 0.98), (0.26, -0.62, 1.24), STEEL, (172, 178, 182))
fr.mesh.box((0.22, -0.66, 0.56), (0.26, -0.62, 0.82), STEEL, (172, 178, 182))
fr.mesh.box((-0.14, -0.64, 1.18), (0.14, -0.62, 1.32), PAINT, BLUE_MED)
fr.occupies((-0.34, -0.64, 0), (0.34, 0, 1.50))
fr.mesh.make()

# ---------------------------------------------------------------------------------------------------- 3. PATIENT RESTROOM
sets.bathroom(p, (-3.45, Y0 + 0.02, F), 90, width=2.10, mirror='real', basin=2523,
              tiles=BATH_T, tile_colour=(255, 255, 255), towel=TEAL, tub=False, seed=40)

# ---------------------------------------------------------------------------------------------------- 4. CENTRAL HALLWAY SIGNS & SCALE
# Room plaques beside each doorway in the hallway
hang(P_X_HALL_W + WALL_T / 2 + 0.01, -2.65, 1.62, 0, 'mq_pl_bath', 0.42, 0.13, 'pl_bath', frame=GREEN_DARK)
hang(P_X_HALL_E - WALL_T / 2 - 0.01, 1.88, 1.62, 180, 'mq_pl_exam', 0.46, 0.14, 'pl_exam', frame=GREEN_DARK)
hang(P_X_HALL_E - WALL_T / 2 - 0.01, -0.82, 1.62, 180, 'mq_pl_doc', 0.46, 0.14, 'pl_doc', frame=GREEN_DARK)

# Clinic height-and-weight medical scale at the south end of the hallway (y = -5.18)
sc = sets.Set(p, 'medical scale', (-0.95, Y0, F), 90, 45)
scm = sc.mesh
scm.box((-0.18, -0.46, 0.0), (0.18, -0.06, 0.08), STEEL, (186, 192, 196))
scm.box((-0.14, -0.42, 0.08), (0.14, -0.10, 0.095), PAINT, (58, 62, 60))   # black rubber foot mat
scm.box((-0.05, -0.12, 0.08), (0.05, -0.06, 1.56), PAINT, (230, 232, 226)) # upright column
scm.box((-0.24, -0.18, 1.48), (0.24, -0.04, 1.58), STEEL, (198, 202, 206)) # balance beam
scm.box((-0.04, -0.34, 1.58), (0.04, -0.08, 1.60), STEEL, (182, 186, 190)) # height rod
scm.solid((-0.18, -0.46, 0), (0.18, -0.04, 1.60))
sc.occupies((-0.18, -0.46, 0), (0.18, -0.04, 1.62))
scm.make()
hang(-0.95, Y0 + 0.02, 1.98, 90, CAL_T, 0.48, 0.48, 'hall_cal', frame=OAK_DARK)

# ---------------------------------------------------------------------------------------------------- 5. EXAM ROOM 1 (NE)
# Examination table against EAST wall (x = 3.92, clear of NE window at x = 1.88..2.71!)
ex = sets.Set(p, 'exam table', (3.92, 1.55, F), 180, 50)
exm = ex.mesh
exm.box((-0.96, -0.74, 0.0), (0.96, -0.04, 0.72), PAINT, (226, 232, 228))           # storage cabinet base
exm.box((-0.94, -0.755, 0.38), (0.94, -0.735, 0.68), PAINT, (238, 242, 240))        # drawer faces
exm.box((-0.94, -0.755, 0.08), (0.94, -0.735, 0.34), PAINT, (238, 242, 240))
# Padded clinic-green vinyl exam cushion + white crinkle paper roll
exm.box((-1.00, -0.78, 0.72), (1.00, -0.02, 0.84), PAINT, VINYL_GREEN)
exm.box((-0.96, -0.74, 0.84), (0.64, -0.06, 0.86), PAINT, (248, 248, 244))          # white exam paper sheet
exm.rod((0.76, -0.74, 0.82), (0.76, -0.06, 0.82), 0.065, PAINT, (248, 248, 244), sides=10)  # paper roll
# Chrome step stool tucked beside exam table (accurate low collision!)
exm.box((-0.24, -1.04, 0.18), (0.24, -0.78, 0.22), STEEL, (186, 192, 196))
exm.box((-0.22, -1.02, 0.0), (-0.18, -0.98, 0.18), STEEL, (158, 164, 168))
exm.box((0.18, -1.02, 0.0), (0.22, -0.98, 0.18), STEEL, (158, 164, 168))
exm.solid((-1.00, -0.78, 0), (1.00, 0, 0.86))
exm.solid((-0.24, -1.04, 0), (0.24, -0.78, 0.22))
ex.occupies((-1.00, -1.04, 0), (1.00, 0, 0.90))
exm.make()

# Stainless sink & med cabinet counter along the SOUTH wall of Exam Room (x = 1.95, y = -0.69)
es = sets.Set(p, 'exam sink', (1.95, P_Y_MID + WALL_T / 2, F), 90, 52)
esm = es.mesh
esm.box((-0.90, -0.60, 0.0), (0.90, -0.02, 0.86), PAINT, (226, 230, 226))
esm.box((-0.92, -0.62, 0.86), (0.92, -0.02, 0.90), STEEL, (192, 196, 200))
esm.box((-0.92, -0.06, 0.90), (0.92, -0.02, 1.02), STEEL, (192, 196, 200))
esm.box((-0.62, -0.48, 0.90), (-0.10, -0.14, 0.912), STEEL, (102, 108, 114))
esm.rod((-0.36, -0.31, 0.912), (-0.36, -0.31, 0.918), 0.036, STEEL, (42, 44, 48), sides=8)
# Cotton ball jar & tongue depressor jar + upper wall medicine cabinet
esm.rod((0.30, -0.30, 0.90), (0.30, -0.30, 1.04), 0.048, PAINT, (238, 240, 238), sides=8)
esm.rod((0.50, -0.28, 0.90), (0.50, -0.28, 1.02), 0.042, PAINT, (214, 184, 128), sides=8)
esm.box((-0.55, -0.26, 1.56), (0.55, -0.02, 2.18), PAINT, (236, 240, 238))
esm.box((-0.01, -0.275, 1.58), (0.01, -0.255, 2.16), STEEL, (152, 158, 162))
esm.solid((-0.92, -0.62, 0), (0.92, 0, 0.90))
es.occupies((-0.92, -0.62, 0), (0.92, 0, 2.20))
esm.make()
sets.tap(p, (2.31, P_Y_MID + WALL_T / 2 + 0.14, F + 0.90), 90, seed=53)

# Privacy curtain rail hanging from ceiling beside the exam table (neatly pulled back!)
curt_set = sets.Set(p, 'privacy curtain', (2.68, 2.55, F), 270, 54)
cm_ = curt_set.mesh
cm_.rod((0, -0.95, H - F - 0.18), (0, 0.95, H - F - 0.18), 0.016, STEEL, (186, 190, 194), sides=6)
cm_.box((-0.02, 0.35, 0.42), (0.02, 0.95, H - F - 0.20), CURT_T, (255, 255, 255), solid=True)
cm_.make()

# Compact rolling stainless instrument cart inside Exam Room (clear of door, window & table!)
cart = sets.Set(p, 'instrument cart', (0.85, 2.95, F), 270, 55)
ctm = cart.mesh
ctm.box((-0.34, -0.22, 0.80), (0.34, 0.22, 0.83), STEEL, (206, 210, 214))
ctm.box((-0.34, -0.22, 0.34), (0.34, 0.22, 0.37), STEEL, (192, 196, 200))
for lx in (-0.32, 0.29):
    for ly in (-0.20, 0.17):
        ctm.box((lx, ly, 0.04), (lx + 0.03, ly + 0.03, 0.83), STEEL, (164, 168, 172))
        ctm.rod((lx + 0.015, ly + 0.015, 0.0), (lx + 0.015, ly + 0.015, 0.045), 0.025, PAINT, (42, 44, 46), sides=6)
ctm.rod((-0.18, 0.0, 0.83), (-0.18, 0.0, 0.95), 0.042, PAINT, (242, 244, 240), sides=8)
ctm.rod((-0.04, 0.04, 0.83), (-0.04, 0.04, 0.93), 0.032, PAINT, (186, 118, 42), sides=8)
ctm.box((0.06, -0.10, 0.83), (0.28, 0.14, 0.845), PAINT, (72, 114, 92))
ctm.solid((-0.34, -0.22, 0), (0.34, 0.22, 0.85))
cart.occupies((-0.34, -0.22, 0), (0.34, 0.22, 0.96))
ctm.make()

# Patient chair inside Exam Room (facing NORTH +y toward eye chart/window with clear view!)
prop(1721, 0.72, 0.05, 90, spin=180)
# Snellen eye chart on west wall of Exam Room (facing east toward patient!)
hang(P_X_HALL_E + WALL_T / 2 + 0.01, 2.55, 1.72, 0, EYE_T, 0.64, 0.64, 'eye_chart', frame=(148, 154, 158))

# ---------------------------------------------------------------------------------------------------- 6. DOCTOR'S OFFICE (SE)
# Doctor's oak desk (centered at x = 2.15, y = -3.15, well clear of bookcase!)
dd_s = sets.Set(p, 'doctor desk', (2.15, -3.15, F), 180, 60)
ddm = dd_s.mesh
ddm.box((-0.80, -0.38, 0.72), (0.80, 0.38, 0.76), OAK_T, (226, 200, 166))
ddm.box((-0.78, -0.36, 0.0), (-0.34, 0.34, 0.72), OAK_T, (194, 152, 108))
ddm.box((0.34, -0.36, 0.0), (0.78, 0.34, 0.72), OAK_T, (194, 152, 108))
ddm.box((-0.34, -0.32, 0.16), (0.34, -0.28, 0.72), PAINT, OAK_DARK)                # modesty panel
# Open folder, blotter pad & pen cup
ddm.box((-0.26, -0.18, 0.76), (0.28, 0.24, 0.768), PAINT, GREEN_DARK)
ddm.box((-0.18, -0.10, 0.768), (0.14, 0.16, 0.78), PAINT, (242, 238, 224))
ddm.rod((-0.56, -0.14, 0.76), (-0.56, -0.14, 0.85), 0.036, PAINT, GREEN_DARK, sides=8)
ddm.solid((-0.80, -0.38, 0), (-0.34, 0.38, 0.76))
ddm.solid((0.34, -0.38, 0), (0.80, 0.38, 0.76))
ddm.solid((-0.80, -0.38, 0.72), (0.80, 0.38, 0.76))
dd_s.occupies((-0.80, -0.38, 0), (0.80, 0.38, 0.90))
ddm.make()

# CRT PC & desk lamp & phone & coffee mug on Doctor's desk
prop(2190, 2.18, -3.62, 0, z=F + 0.76, collide=False)   # screen faces +x EAST toward doctor!
prop(2196, 2.02, -2.68, 180, z=F + 0.76, collide=False) # desk lamp
sets.telephone(p, (2.28, -2.62, F + 0.76), 0, colour=(48, 52, 50), seed=62)
sets.cup(p, (2.34, -3.02, F + 0.76), 0, (242, 236, 224), mug=True, seed=63)

# Doctor's swivel chair (1806 front is +y -> spin=180 aligns front to facing 180 = -x WEST!)
prop(1806, 2.98, -3.15, 180, spin=180)
# Two visitor chairs facing +x EAST across the desk (clear knee space!)
prop(1721, 1.18, -2.75, 0, spin=180)
prop(1721, 1.18, -3.55, 0, spin=180)

# Medical reference bookcase against NORTH wall of Doctor's Office (y = P_Y_MID - WALL_T / 2)
sets.shelves(p, (2.15, P_Y_MID - WALL_T / 2, F), 270, units=2, levels=4, height=1.95, goods=('paper', 'cleaning', 'preserves'),
             frame=OAK_T, colour=(196, 158, 114), seed=64)

# Filing cabinet tucked cleanly against EAST wall of Doctor's Office (clear of south wall & SE window!)
prop(2007, X1 - 0.30, -4.15, 180)  # drawers face -x west into office
prop(2253, 0.42, -4.65, 0)         # potted plant in SW corner of Doctor's Office

# Framed Medical School Diploma & wall art in Doctor's Office
hang(X1 - 0.02, -3.15, 1.85, 180, DIP_T, 0.96, 0.48, 'diploma', frame=OAK_DARK)
hang(P_X_HALL_E + WALL_T / 2 + 0.01, -3.75, 1.82, 0, HYD_T, 0.64, 0.64, 'doc_poster', frame=GREEN_DARK)

# Finalize prop collision boxes (attached to a tiny hidden marker inside the ceiling)
prop_col.mesh.box((X0, Y0, H - 0.01), (X0 + 0.02, Y0 + 0.02, H), PAINT, CREAM)
prop_col.mesh.make()

# ---------------------------------------------------------------------------------------------------- ceiling lamps
sets.ceiling_lamps(p, (-6.80, 1.55, F), 270, H - F, rows=1, columns=2, spacing=(2.8, 2.2), style='panel', colour=(255, 248, 232))
sets.ceiling_lamps(p, (-2.63, 1.75, F), 270, H - F, rows=1, columns=1, spacing=(2.2, 2.2), style='panel', colour=(255, 248, 232))
sets.ceiling_lamps(p, (-7.00, -2.95, F), 270, H - F, rows=1, columns=1, spacing=(2.2, 2.2), style='panel', colour=(255, 248, 232))
sets.ceiling_lamps(p, (-3.25, -3.65, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='panel', colour=(250, 252, 248))
sets.ceiling_lamps(p, (1.95, 1.55, F), 270, H - F, rows=1, columns=1, spacing=(2.2, 2.2), style='panel', colour=(255, 250, 238))
sets.ceiling_lamps(p, (1.95, -2.95, F), 270, H - F, rows=1, columns=1, spacing=(2.2, 2.2), style='panel', colour=(255, 246, 228))

# ---------------------------------------------------------------------------------------------------- people (4 total)
CLERK = (DESK_X, -0.92)            # Nurse / Receptionist behind reception desk (model 150 WFYBU)
PAY = (DESK_X, 1.40)               # Patient standing at check-in desk
NODES = [
    (DOOR_C, 8.00), (DOOR_C, 2.40), (DESK_X, 1.40), (-5.85, 1.40),
    (-6.35, 0.05), (-0.95, 1.05), (-0.95, -1.75), (-0.95, -3.65),
]
LINKS = '1-2,2-3,3-4,4-5,2-6,6-7,7-8'
EXITS = [(-18.5, 11.8), (13.5, 11.8)]   # out past building corners on parking lot (out of sight!)
SPOTS = [(3, 180), (5, 180), (4, 90), (6, 270)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y, z=F):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, z + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, -0.3), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.MedicalQuebrados]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.MedicalQuebrados]
Center=%s
Radius=45
PickRadius=30
Max=1
Interval=25,50
Clerk=150, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=3, %.0f
''' % (box, ANGLE % 360, node(-2.6, 0.0), *local(*CLERK, F + 1.0), turn(0),
       node(*EXITS[0], z=-0.02), node(*EXITS[1], z=-0.20),
       '\n'.join('Node%d=%s' % (i + 1, node(*q, z=-0.06 if i == 0 else F)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(180))

# Crowd: 1 Doctor in white lab coat in Exam Room + 1 Waiting Patient sitting in Waiting Room
CROWD = [
    (70, (1.85, 1.55), 270, 'COP_AMBIENT, Copbrowse_loop'),         # Doctor facing east toward exam table
    (158, (-8.52, 1.75), 270, 'PED, SEAT_idle'),                   # Desert local sitting in waiting chair facing east
]
p.ini += '\n[Crowd.MedicalQuebrados]\nRadius=45\nCenter=%s\n' % node(-2.6, 0.0) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(DOOR_C, 8.0, 0.4)
p.opening((DOOR_X0, Y1, F), (DOOR_X1, 4.14, F + 2.06), axis=1)
p.opening((STORE_X0, Y1, F + 0.24), (DOOR_X0 - 0.06, 4.14, STORE_Z1), axis=1)
p.opening((DOOR_X1 + 0.06, Y1, F + 0.24), (STORE_X1, 4.14, STORE_Z1), axis=1)
for a, b in NORTH_WINS:
    p.opening((a, Y1, WIN_SILL), (b, 4.008, WIN_HEAD), axis=1)
for a, b in SOUTH_WINS:
    p.opening((a, -5.375, WIN_SILL), (b, Y0, WIN_HEAD), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (DOOR_C, 2.35),
    'reception desk': PAY,
    'behind reception': CLERK,
    'waiting room': (-6.25, 1.65),
    'rx pickup window': (-6.35, 0.10),
    'pharmacy door': (-4.00, -1.45),
    'pharmacy inside': (-6.35, -2.55),
    'hallway middle': (-0.95, -1.75),
    'hallway south': (-0.95, -4.35),
    'restroom inside': (-2.65, -3.55),
    'exam room inside': (1.45, 1.55),
    'doctor office inside': (0.85, -2.75),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_C, 2.35, 1.65), (-3.02, 1.40, 1.65), (-3.02, -1.15, 1.65),
    (-6.25, 1.75, 1.65), (-8.10, 1.75, 1.65), (-6.35, 0.15, 1.65),
    (-6.35, -2.55, 1.65), (-7.20, -3.80, 1.65),
    (-0.95, 1.05, 1.65), (-0.95, -1.75, 1.65), (-0.95, -3.65, 1.65),
    (-2.65, -3.55, 1.65), (1.45, 1.55, 1.65), (0.85, -2.75, 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-2.63, 18.5, 2.4), (-2.63, 4.0, 2.0), (1280, 800), 60)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-2.70, -0.68, 19.5), (-2.70, -0.65, 0.0), (1280, 800), 50, cut=B.position[2] + 2.85)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-2.63, 3.25, 1.68), (-3.95, -0.65, 1.25), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-8.55, 3.15, 1.68), (-2.80, -0.25, 1.15), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    exam = look((0.25, 3.15, 1.68), (3.15, 0.95, 1.05), (1280, 800), 80)
    exam.save(os.path.join(folder, 'exam.png'))
    office = look((0.25, -4.55, 1.68), (2.65, -2.45, 1.15), (1280, 800), 80)
    office.save(os.path.join(folder, 'office.png'))
    pharmacy = look((-8.60, -4.45, 1.68), (-5.45, -1.65, 1.25), (1280, 800), 80)
    pharmacy.save(os.path.join(folder, 'pharmacy.png'))
    restroom = look((-2.15, -2.55, 1.68), (-3.65, -4.85, 1.15), (1280, 800), 82)
    restroom.save(os.path.join(folder, 'restroom.png'))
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
