"""Bayside Outfitters: the east retail unit of sfn_town03 on the curving main street of Bayside, San Andreas, 1992.

A coastal workwear and everyday apparel shop fitting the building's painted clothing storefront window (jackets, denim,
sweaters, and flannels). Warm honey-maple floorboards, salt-cream plaster walls with slate-navy tongue-and-groove
wainscoting, brass-and-oak garment racks, a folded-denim display table, a navy-and-oak checkout counter with vintage
till and corded phone, a real double glass entrance door with transom, a wide white-mullioned storefront window with a
3D window display, a changing corner with CJ's wardrobe, a fitting bench with a tall brass mirror, and a framed map
of San Fierro Bay.

The west storefront unit and the three rear/side steel service doors stay closed to the rest of the building.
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

p = Place('TownBayside', 'sfn_town03', (-2512, 2283), 101560, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# ---------------------------------------------------------------------------------------------------- geometry
# sfn_town03 has identity rotation. Sidewalk height along the entire storefront and east wall is flat at z = -5.273.
F, H = -5.22, -1.95                    # 5.3 cm threshold above sidewalk (-5.273), clears ground check; 3.27 m ceiling
X0, X1 = 0.16, 9.16                    # inner faces of west party wall and east outer wall (9.00 m wide)
Y1 = -0.25                             # inner face of north back wall (clear of east alleydoor2 at y = -0.133)

# Angled south-west storefront wall: outer plane connects (0.0, -4.055) to (9.344, -8.281).
P0 = np.array([0.0, -4.055])
P1 = np.array([9.344, -8.281])
FRONT_LEN = float(np.linalg.norm(P1 - P0))
T = (P1 - P0) / FRONT_LEN              # unit tangent L -> R along front wall
N_IN = np.array([-T[1], T[0]])         # unit normal pointing INTO the shop
N_OUT = -N_IN                          # unit normal pointing OUT to street
FRONT_DEG = math.degrees(math.atan2(T[1], T[0]))      # -24.336 deg
SET_FRONT = FRONT_DEG - 90.0                          # sets.Set adds +90 to facing, so local +x aligns with T
IN_DEG = math.degrees(math.atan2(N_IN[1], N_IN[0]))   # +65.664 deg
WALL_V = 0.50                          # inner face of angled front wall (0.125 m behind 0.375 m painted recess)


def front_xy(u, v):
    return P0 + u * T + v * N_IN


def front_y_at_x(x, v):
    """Find building y on the line offset `v` inward from P0..P1 at a given building `x`."""
    # P0.x + u*T.x + v*N_IN.x = x
    u = (x - P0[0] - v * N_IN[0]) / T[0]
    return float(P0[1] + u * T[1] + v * N_IN[1])


def front_u_at_x(x, v):
    return float((x - P0[0] - v * N_IN[0]) / T[0])


# Exact inner corners of the right-trapezoid room
Y0_W = front_y_at_x(X0, WALL_V)        # ~ -3.58
Y0_E = front_y_at_x(X1, WALL_V)        # ~ -7.65
U_W = front_u_at_x(X0, WALL_V)         # ~ -0.05
U_E = front_u_at_x(X1, WALL_V)         # ~  9.83

# Door and window bounds measured along front wall frame (origin P0, tangent T, inward N_IN).
# Note: sfn_town03's original jambs run along world Y, so recess (v=0.375) shifts slightly left of outer (v=0).
DOOR_OUT = (0.720, 2.948)              # outer face (v=0.0)
DOOR_IN = (0.549, 2.780)               # recess face (v=0.375)
DOOR_Z0, DOOR_Z1 = -5.375, -2.344
DOOR_TOP = F + 2.10                    # top of swinging glass doors (-3.15); glass transom goes up to -2.344
DOOR_L_HINGE = 0.72                    # left leaf hinge u (2 * 0.95 = 1.90 m total leaf width)
DOOR_R_HINGE = 2.62                    # right leaf hinge u -> center u = 1.67
DOOR_C_U = (DOOR_L_HINGE + DOOR_R_HINGE) / 2.0

WIN_OUT = (4.063, 9.801)               # outer face (v=0.0)
WIN_IN = (3.895, 9.634)                # recess face (v=0.375)
WIN_SILL, WIN_HEAD = -5.086, -2.344
WIN_PANE_V = 0.39                      # glass plane just inside recess face

# ---------------------------------------------------------------------------------------------------- textures
# Ceiling plaster & back-wall brick come from kit/sets.py TEXTURES ('whiteceil_int', 'des_brick1').


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='georgiab', inner_border=None):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 28))
    if inner_border:
        d.rectangle((14, 14, w - 15, h - 15), outline=inner_border, width=2)
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.86 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


CREAM = (242, 236, 222)
SALT = (246, 242, 232)
NAVY = (34, 56, 78)
SLATE_BLUE = (62, 88, 112)
BURGUNDY = (128, 48, 52)
FOREST = (48, 80, 62)
BRASS = (188, 152, 84)
INK = (34, 38, 42)
OAK_LIGHT = (214, 180, 136)
OAK_MID = (176, 134, 88)
OAK_DARK = (104, 72, 46)
BRONZE = (44, 38, 34)
ALU_WHITE = (228, 228, 222)
STEEL = sets.STEEL

# Honey-maple plank hardwood floor (warm, clean, clearly not dirt!)
rng = np.random.RandomState(21)
fl = np.zeros((128, 128, 3), dtype=float)
for row in range(8):
    y0 = row * 16
    shade = rng.uniform(-11, 11)
    tone = np.array([186, 142, 92]) + shade
    fl[y0:y0 + 16, :] = tone
    fl[y0:y0 + 1, :] -= 34
    joint = (row * 37 + 14) % 128
    fl[y0:y0 + 16, joint:joint + 1] -= 28
fl += rng.normal(0, 3.5, (128, 128, 1))
FLOOR_T = p.texture('bo_floor', Image.fromarray(np.clip(fl, 0, 255).astype(np.uint8)), plain=True)

# Clean salt-cream plaster wall texture
pl = np.random.RandomState(22).normal(240, 2.5, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('bo_paint', Image.fromarray(np.clip(pl, 0, 255).astype(np.uint8)), plain=True)

# Coastal salt-cream vertical shiplap boards (full floor-to-ceiling cladding on side and front walls)
rng_w = np.random.RandomState(23)
wn = np.zeros((128, 128, 3), dtype=float)
for x in range(0, 128, 16):
    shade = rng_w.uniform(-3.5, 3.5)
    wn[:, x:x + 16] = np.array([239, 233, 219]) + shade
    wn[:, x:x + 2] -= 18
    wn[:, x + 2:x + 3] += 5
wn += rng_w.normal(0, 2.0, (128, 128, 1))
SHIP_T = p.texture('bo_shiplap', Image.fromarray(np.clip(wn, 0, 255).astype(np.uint8)), plain=True)

# Warm honey-oak wood for counters, tables, shelves
rng_o = np.random.RandomState(24)
ok = np.zeros((128, 128, 3), dtype=float)
ok[:, :] = (178, 136, 88)
for y in range(0, 128, 4):
    ok[y:y + 4, :] += rng_o.uniform(-6, 6)
ok += rng_o.normal(0, 3.0, (128, 128, 1))
OAK_T = p.texture('bo_oak', Image.fromarray(np.clip(ok, 0, 255).astype(np.uint8)), plain=True)

# Ribbed navy-charcoal woven entrance mat
mat_img = Image.new('RGB', (64, 64), (36, 48, 64))
dm = ImageDraw.Draw(mat_img)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(22, 30, 42))
MAT_T = p.texture('bo_mat', mat_img, plain=True)

# Crisp woven folded fabric texture for stacked knitwear
fab = np.zeros((64, 64, 3), dtype=float) + 236
fab[::4, :, :] -= 10
fab[:, ::4, :] -= 8
fab += np.random.RandomState(25).normal(0, 2.5, (64, 64, 1))
FABRIC_T = p.texture('bo_fabric', Image.fromarray(np.clip(fab, 0, 255).astype(np.uint8)), plain=True)

# Signs
sign('bo_ext_sign', (1024, 256), NAVY, [
    (0.45, 'BAYSIDE OUTFITTERS', .48, CREAM),
    (0.80, 'WORKWEAR  •  DENIM  •  COASTAL GOODS', .15, BRASS),
], border=CREAM, inner_border=BRASS, face='georgiab')

sign('bo_banner', (512, 128), NAVY, [
    (0.44, 'BAYSIDE OUTFITTERS', .38, CREAM),
    (0.76, 'EST. 1992  •  SAN ANDREAS', .16, BRASS),
], border=BRASS, face='georgiab')

sign('bo_hours', (256, 256), CREAM, [
    (0.18, 'OPEN', .22, NAVY),
    (0.42, 'Mon - Sat  9 - 7', .11, INK),
    (0.57, 'Sunday  10 - 5', .11, INK),
    (0.74, 'Fitting Room', .095, SLATE_BLUE),
    (0.86, 'Open Inside', .095, SLATE_BLUE),
], border=NAVY, face='arialbd')

sign('bo_table_card', (256, 128), CREAM, [
    (0.36, 'DENIM & KNITS', .20, NAVY),
    (0.70, '20% Off Flannels', .17, BURGUNDY),
], border=NAVY, face='arialbd')

sign('bo_fitting', (256, 128), NAVY, [
    (0.50, 'FITTING ROOM', .26, CREAM),
], border=BRASS, face='georgiab')

# Clean 1992 Bayside wall calendar
cal = Image.new('RGB', (256, 256), (244, 240, 230))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 74), fill=NAVY)
dc.text((128, 30), 'BAYSIDE', font=font(24, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 56), 'SEPTEMBER 1992', font=font(17, 'arialbd'), fill=BRASS, anchor='mm')
for i, ch in enumerate(('S', 'M', 'T', 'W', 'T', 'F', 'S')):
    dc.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=BURGUNDY if i == 0 else NAVY, anchor='mm')
dc.line((10, 105, 246, 105), fill=(180, 174, 162), width=2)
day = 1  # September 1992 started on Tuesday (index 2)
for r in range(6):
    for c in range(7):
        if r == 0 and c < 2:
            continue
        if day > 30:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 12:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=BURGUNDY, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=OAK_DARK, width=4)
CAL_T = p.texture('bo_cal', cal)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh

# Floor trapezoid (winding CCW viewed from above -> normal +z)
floor_poly = [(X0, Y0_W, F), (X1, Y0_E, F), (X1, Y1, F), (X0, Y1, F)]
m.face(floor_poly, (0, 0, 1), FLOOR_T, (255, 255, 255), 1.1)
# Ceiling trapezoid: warm cream plaster with exposed dark walnut timber beams (clipped cleanly to the angled front wall)
ceil_poly = [(X0, Y0_W, H), (X1, Y0_E, H), (X1, Y1, H), (X0, Y1, H)]
m.face(ceil_poly, (0, 0, -1), 'whiteceil_int', (238, 228, 210), 2.0, light=0.90)
BEAM_COL = (146, 114, 84)
# Exposed north-south timber beams spanning angled front wall (tucked slightly behind inner face so zero gap) to north brick wall
for bx in (2.12, 4.16, 6.20):
    yf = front_y_at_x(bx + 0.085, WALL_V)
    m.box((bx - 0.085, yf, H - 0.20), (bx + 0.085, Y1, H), sets.WOOD, BEAM_COL, skip='Z')
    m.box((bx - 0.095, Y1 - 0.18, H - 0.28), (bx + 0.095, Y1, H - 0.20), sets.WOOD, BEAM_COL, skip='Z')
# North and side ceiling edge timber plates
m.box((X0, Y1 - 0.12, H - 0.14), (X1, Y1, H), sets.WOOD, BEAM_COL, skip='Z')
m.box((X0, front_y_at_x(X0 + 0.10, WALL_V), H - 0.14), (X0 + 0.10, Y1, H), sets.WOOD, BEAM_COL, skip='Z')
m.box((X1 - 0.10, Y0_E, H - 0.14), (X1, Y1, H), sets.WOOD, BEAM_COL, skip='Z')
# Floor slab collision extending slightly past angled front to meet sidewalk seamlessly
m.solid((X0 - 0.16, Y0_E - 0.65, F - 0.18), (X1 + 0.18, Y1 + 0.18, F))

# Extend floor cleanly under the front door recess to outer wall line v = -0.02
dl = front_xy(DOOR_OUT[0] - 0.02, -0.02)
dr = front_xy(DOOR_OUT[1] + 0.02, -0.02)
dil = front_xy(DOOR_IN[0] - 0.02, WALL_V + 0.02)
dir_ = front_xy(DOOR_IN[1] + 0.02, WALL_V + 0.02)
m.face([(dl[0], dl[1], F), (dr[0], dr[1], F), (dir_[0], dir_[1], F), (dil[0], dil[1], F)],
       (0, 0, 1), FLOOR_T, (255, 255, 255), 1.1)


def straight_wall(axis, at, a0, a1, facing, texture=SHIP_T, colour=(255, 255, 255), tile=1.35):
    """Full-height single-material interior wall with crisp navy skirting and cream cornice."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
    m.face([pt(a0, F), pt(a1, F), pt(a1, H), pt(a0, H)], normal, texture, colour, tile)
    # Skirting board and cornice (no waist-height split)
    for z0, z1, col, deep in ((F, F + 0.11, NAVY, 0.022),
                              (H - 0.08, H, CREAM, 0.025)):
        v0, v1 = sorted((at, at + deep * facing))
        lo, hi = ((v0, a0, z0), (v1, a1, z1)) if axis == 0 else ((a0, v0, z0), (a1, v1, z1))
        m.box(lo, hi, PAINT, col)
    # Collision slab behind wall
    w0, w1 = sorted((at, at - 0.10 * facing))
    lo, hi = ((w0, a0, F), (w1, a1, H)) if axis == 0 else ((a0, w0, F), (a1, w1, H))
    m.solid(lo, hi)


straight_wall(0, X0, Y0_W, Y1, 1)                                              # west party wall: cream vertical shiplap
straight_wall(0, X1, Y0_E, Y1, -1)                                             # east exterior wall: cream vertical shiplap
straight_wall(1, Y1, X0, X1, -1, texture='des_brick1', colour=(236, 218, 204), tile=1.6)  # north back wall: warm brick
m.make()

# Angled front inner wall built cleanly in its own front-wall Set!
# Set local frame: origin P0 at z=0, local +x along T (left->right), local +y along N_IN (into room).
fset = sets.Set(p, 'front wall', (float(P0[0]), float(P0[1]), 0.0), SET_FRONT, 10)
fm = fset.mesh
front_holes = [
    (DOOR_IN[0], DOOR_IN[1], F, DOOR_Z1),
    (WIN_IN[0], min(WIN_IN[1], U_E), WIN_SILL, WIN_HEAD),
]
cuts = sorted({U_W, U_E, *(v for h in front_holes for v in h[:2])})
for u0, u1 in zip(cuts, cuts[1:]):
    gaps = sorted(h[2:] for h in front_holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
    z = F
    for g0, g1 in gaps + [(H, H)]:
        if g0 - z > 0.005:
            # Full-height coastal cream vertical shiplap boards from floor to ceiling
            fm.face([(u0, WALL_V, z), (u1, WALL_V, z), (u1, WALL_V, g0), (u0, WALL_V, g0)],
                    (0, 1, 0), SHIP_T, (255, 255, 255), 1.35)
            # Solid collision slab (only on wall segments outside openings)
            fm.solid((u0, WALL_V, z), (u1, WALL_V + 0.08, g0))
        z = max(z, g1)
    # Skirting board and cornice along front wall where not inside an opening
    for z0, z1, col, deep in ((F, F + 0.11, NAVY, 0.022),
                              (H - 0.08, H, CREAM, 0.025)):
        if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in front_holes):
            fm.box((u0, WALL_V, z0), (u1, WALL_V + deep, z1), PAINT, col)

# Doorway dark-bronze frame & side jamb fillers spanning the FULL angled wall thickness (v = -0.005 .. WALL_V + 0.02)
# Closes every sliver between sfn_town03's outer Y-aligned jambs and our 2 x 0.95 m double doors.
fm.box((DOOR_IN[0] - 0.03, -0.005, F - 0.02), (DOOR_L_HINGE, WALL_V + 0.02, DOOR_Z1 + 0.02), PAINT, BRONZE, solid=True)
fm.box((DOOR_R_HINGE, -0.005, F - 0.02), (DOOR_OUT[1] + 0.03, WALL_V + 0.02, DOOR_Z1 + 0.02), PAINT, BRONZE, solid=True)
fm.box((DOOR_L_HINGE - 0.02, -0.005, DOOR_TOP - 0.03), (DOOR_R_HINGE + 0.02, WALL_V + 0.02, DOOR_TOP + 0.06), PAINT, BRONZE, solid=True)
fm.box((DOOR_L_HINGE - 0.02, -0.005, DOOR_Z1 - 0.05), (DOOR_R_HINGE + 0.02, WALL_V + 0.02, DOOR_Z1 + 0.02), PAINT, BRONZE, solid=True)
# Solid bronze threshold sill filling the tiny 2.3 cm step between sidewalk/building base and interior floor
fm.box((DOOR_IN[0] - 0.03, -0.005, DOOR_Z0 - 0.02), (DOOR_OUT[1] + 0.03, WALL_V + 0.02, F - 0.002), PAINT, BRONZE, solid=True)

# White-painted aluminum storefront window frame matching storefront_right.png (4 crisp panes), FULL wall thickness
WU0, WU1 = WIN_IN[0], min(WIN_IN[1], U_E)
WMID = (WU0 + WU1) / 2.0
WBAR = F + 2.14
for u0, u1, z0, z1 in (
    (WU0 - 0.02, max(WU1, WIN_OUT[1]) + 0.02, WIN_SILL - 0.005, WIN_SILL + 0.05),
    (WU0 - 0.02, max(WU1, WIN_OUT[1]) + 0.02, WIN_HEAD - 0.05, WIN_HEAD + 0.005),
    (WU0 - 0.02, WU1 + 0.02, WBAR - 0.035, WBAR + 0.035),
    (WU0 - 0.02, WU0 + 0.06, WIN_SILL - 0.005, WIN_HEAD + 0.005),
    (WU1 - 0.06, max(WU1, WIN_OUT[1]) + 0.02, WIN_SILL - 0.005, WIN_HEAD + 0.005),
    (WMID - 0.035, WMID + 0.035, WIN_SILL, WIN_HEAD),
):
    fm.box((u0, -0.005, z0), (u1, WALL_V + 0.02, z1), PAINT, ALU_WHITE)
# Crisp interior oak windowsill
fm.box((WU0 - 0.02, WIN_PANE_V + 0.02, WIN_SILL - 0.025), (WU1 + 0.02, WALL_V + 0.05, WIN_SILL + 0.015), OAK_T, (226, 200, 162))
fm.make()

# Clear glass for both the wide storefront window and the door transom
sets.glass(p)
gl = sets.Set(p, 'front glass', (float(P0[0]), float(P0[1]), 0.0), SET_FRONT, 11)
gl.mesh.face([(WU0 + 0.055, WIN_PANE_V, WIN_SILL + 0.05), (WU1 - 0.055, WIN_PANE_V, WIN_SILL + 0.05),
              (WU1 - 0.055, WIN_PANE_V, WIN_HEAD - 0.05), (WU0 + 0.055, WIN_PANE_V, WIN_HEAD - 0.05)],
             (0, 1, 0), 'a51_glass', (218, 228, 234), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
gl.mesh.solid((WU0, WIN_PANE_V - 0.02, WIN_SILL), (WU1, WIN_PANE_V + 0.02, WIN_HEAD))
DOOR_V = 0.08                          # place commercial storefront double doors cleanly 8 cm recessed from outer wall face
# Transom glass above the double entrance doors (matches recessed door plane cleanly)
gl.mesh.face([(DOOR_L_HINGE - 0.02, DOOR_V, DOOR_TOP + 0.04), (DOOR_R_HINGE + 0.02, DOOR_V, DOOR_TOP + 0.04),
              (DOOR_R_HINGE + 0.02, DOOR_V, DOOR_Z1 - 0.03), (DOOR_L_HINGE - 0.02, DOOR_V, DOOR_Z1 - 0.03)],
             (0, 1, 0), 'a51_glass', (218, 228, 234), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
gl.mesh.solid((DOOR_L_HINGE - 0.02, DOOR_V - 0.02, DOOR_TOP + 0.04), (DOOR_R_HINGE + 0.02, DOOR_V + 0.02, DOOR_Z1))
gl.mesh.make(glass=True)

# Real double swinging glass doors (2 x shop_narrow = 1.90 m clear doorway, both swing -90..90)
hl = front_xy(DOOR_L_HINGE, DOOR_V)
hr = front_xy(DOOR_R_HINGE, DOOR_V)
door_l = p.door('shop_narrow', (float(hl[0]), float(hl[1]), F), FRONT_DEG, limits=(-90, 90))
door_r = p.door('shop_narrow', (float(hr[0]), float(hr[1]), F), FRONT_DEG + 180.0, limits=(-90, 90))

# Exterior coastal fascia sign mounted flush on the angled front wall above the door and storefront window
_sw, _sh, _sd = 4.90, 0.88, 0.05
_sz0, _sz1 = -2.14, -2.14 + _sh
_a = math.radians(FRONT_DEG)
_ca, _sa = math.cos(_a), math.sin(_a)
_rot = lambda pts: np.column_stack([pts[:, 0] * _ca - pts[:, 1] * _sa, pts[:, 0] * _sa + pts[:, 1] * _ca, pts[:, 2]])
_sv_raw = np.array([
    [-_sw / 2, -_sd, _sz0], [_sw / 2, -_sd, _sz0], [_sw / 2, -_sd, _sz1], [-_sw / 2, -_sd, _sz1],
    [-_sw / 2, 0.01, _sz0], [_sw / 2, 0.01, _sz0], [_sw / 2, 0.01, _sz1], [-_sw / 2, 0.01, _sz1],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5], [0, 3, 7], [0, 7, 4],
                [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn_raw = np.array([[0, -1, 0]] * 4 + [[0, 1, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('bo_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT, (*NAVY, 255), (1.0, 0.0, 1.0)),
]
sign_pos = front_xy(5.80, 0.0)
p.wall_sign([dff.Part(_rot(_sv_raw), _st, _smat, _smats, _suv, _rot(_sn_raw), _sday, _sday)],
            (float(sign_pos[0]), float(sign_pos[1]), 0.0))

# swintops01c_law and swintops01d_law are solid grey stucco concrete walls (their names contain "win").
p.explain('swintops01c_law is still painted glass', 'solid grey exterior stucco wall of sfn_town03, not glass (name contains "win")')
p.explain('swintops01d_law is still painted glass', 'solid grey exterior wall band of sfn_town03, not glass (name contains "win")')

# ---------------------------------------------------------------------------------------------------- cut sfn_town03
# Cut the front right doorway, front right window, and interior room volume out of sfn_town03 (visual + collision).
# Use rotated front-wall frame via p.in_building(B) or local-space box cuts!
# Note: cut.part expects axis-aligned boxes in model coordinates, so for the angled front wall we slice using
# tight rotated coordinates (transformed into a helper Part/Collision call).
def cut_rotated(obj, low, high, origin, deg, is_col=False):
    import copy
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    R = np.array([[ca, sa, 0], [-sa, ca, 0], [0, 0, 1]])
    orig = np.array([origin[0], origin[1], 0.0])
    # Work on a shallow copy with copied vertices so p.original is never mutated
    work = copy.copy(obj)
    work.v = (obj.v - orig) @ R.T
    if is_col:
        res = cut.collision(work, low, high)
    else:
        res = cut.part(work, low, high)
    res.v = res.v @ R + orig
    return res


def front_frame(u0, u1, v0, v1, z0, z1, texture='swintops01c_law', uv=0.25):
    """Build clean masonry jamb/sill/head reveals inside the front wall opening."""
    fr = cut.frame((u0, v0, z0), (u1, v1, z1), 1, texture, uv=uv)
    a = math.radians(FRONT_DEG)
    ca, sa = math.cos(a), math.sin(a)
    R = np.array([[ca, sa, 0], [-sa, ca, 0], [0, 0, 1]])
    orig = np.array([P0[0], P0[1], 0.0])
    fr.v = fr.v @ R + orig
    if fr.normal is not None:
        fr.normal = fr.normal @ R
    return fr


# Cut both openings cleanly across the full angled wall thickness (-0.10 to WALL_V + 0.06)
FRONT_CUTS = [
    ((DOOR_IN[0] - 0.01, -0.10, DOOR_Z0 - 0.02), (DOOR_OUT[1] + 0.01, WALL_V + 0.06, DOOR_Z1 + 0.01)),
    ((WIN_IN[0] - 0.01, -0.10, WIN_SILL - 0.01), (WIN_OUT[1] + 0.01, WALL_V + 0.06, WIN_HEAD + 0.01)),
]
parts = []
for q in B.parts:
    # Remove any original part face inside the front door/window openings (and remove original painted door/win quads)
    qq = dff.Part(q.v.copy(), q.t.copy(), q.mat.copy(), list(q.materials), q.uv.copy(),
                  None if q.normal is None else q.normal.copy(),
                  None if q.day is None else q.day.copy(),
                  None if q.night is None else q.night.copy(),
                  q.name, q.extension, q.flags)
    for lo, hi in FRONT_CUTS:
        qq = cut_rotated(qq, lo, hi, P0, FRONT_DEG, is_col=False)
    parts.append(qq)

# Cut collision cleanly through BOTH front openings only (sfn_town03 is already hollow inside!)
solid = cut_rotated(B.collision, FRONT_CUTS[0][0], FRONT_CUTS[0][1], P0, FRONT_DEG, is_col=True)
solid = cut_rotated(solid, FRONT_CUTS[1][0], FRONT_CUTS[1][1], P0, FRONT_DEG, is_col=True)
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'prop %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def hang_garment(number, x, y, facing, bar_z, top_offset):
    """Hang a GTA SA garment model so its hanger top sits cleanly on a rail at `bar_z`."""
    return prop(number, x, y, facing, z=bar_z - top_offset, collide=False)


def folded_stack(mesh, cx, cy, z, w=0.34, d=0.28, colours=((44, 68, 96), (232, 224, 206), (128, 48, 52))):
    """Neatly stacked folded sweaters / shirts (3-4 layers)."""
    cur = z
    for i, col in enumerate(colours):
        dx = (i % 2) * 0.01 - 0.005
        mesh.box((cx - w / 2 + dx, cy - d / 2, cur), (cx + w / 2 + dx, cy + d / 2, cur + 0.055),
                 FABRIC_T, col, tile=0.35)
        cur += 0.056


def oak_rail(name, x, y, facing, length, rail_z=1.52, double=False, garments=(), seed=0):
    """A custom brass-and-oak clothing rack with optional real hanging GTA garment packs."""
    s = sets.Set(p, name, (x, y, F), facing, seed)
    m = s.mesh
    hl = length / 2.0
    depth = 0.56 if double else 0.44
    hd = depth / 2.0
    # Solid oak base plinth
    m.box((-hl, -hd, 0.0), (hl, hd, 0.08), OAK_T, (216, 182, 138))
    # Dark steel/navy end uprights + brass horizontal crossbar(s)
    for sx in (-hl + 0.05, hl - 0.05):
        m.box((sx - 0.022, -0.022, 0.08), (sx + 0.022, 0.022, rail_z + 0.03), STEEL, NAVY)
        if double:
            m.box((sx - 0.022, -hd + 0.06, 0.08), (sx + 0.022, hd - 0.06, 0.12), STEEL, NAVY)
    m.rod((-hl + 0.05, 0.0, rail_z), (hl - 0.05, 0.0, rail_z), 0.020, STEEL, BRASS, sides=8)
    m.solid((-hl, -hd, 0), (hl, hd, rail_z + 0.06))
    s.occupies((-hl, -hd, 0), (hl, hd, rail_z + 0.10))
    m.make()
    # Hang real GTA garments (their local hanger axis is Y for single packs, X for 2381)
    for u_off, num, top_off, rot_extra in garments:
        pt = s.point(u_off, 0.0, 0.0)
        hang_garment(num, float(pt[0]), float(pt[1]), facing + rot_extra, F + rail_z + 0.01, top_off)
    return s


# ---------------------------------------------------------------------------------------------------- window display deck
# Runs inside the big storefront window along the angled front wall (u = 4.08..9.45, v = 0.50..1.30)
wd = sets.Set(p, 'window display', (float(P0[0]), float(P0[1]), F), SET_FRONT, 30)
wm = wd.mesh
WD_U0, WD_U1 = 4.08, 8.75
WD_V0, WD_V1 = WALL_V + 0.01, 1.28
WD_H = 0.20
wm.box((WD_U0, WD_V0, 0.005), (WD_U1, WD_V1, WD_H), OAK_T, (224, 194, 150), solid=True)
wm.box((WD_U0, WD_V1 - 0.02, 0.005), (WD_U1, WD_V1 + 0.005, 0.075), PAINT, NAVY)
# Low oak risers displaying folded coastal sweaters & denim facing the street (solid so people can't step into them)
for ru, rw, rh in ((4.64, 0.84, 0.22), (6.46, 1.00, 0.26), (8.24, 0.84, 0.20)):
    wm.box((ru - rw / 2, 0.72, WD_H), (ru + rw / 2, 1.18, WD_H + rh), OAK_T, (232, 206, 168))
    wm.solid((ru - rw / 2, 0.52, WD_H), (ru + rw / 2, 1.24, WD_H + rh + 0.28))
    folded_stack(wm, ru - 0.19, 0.95, WD_H + rh, colours=(NAVY, CREAM, BURGUNDY))
    folded_stack(wm, ru + 0.19, 0.95, WD_H + rh, colours=((78, 108, 140), (194, 178, 148), FOREST))
# Slim brass garment rails right in the two window bays (2374 and 2389 rods are along model X -> rot_extra = 180 faces front inward!)
for ru, rlen, num, top_off, rot_e in (
    (5.52, 0.80, 2374, 0.484, 180),   # dark navy plaid flannel
    (7.38, 0.80, 2389, 0.469, 180),   # cream & burgundy windbreaker
):
    rz = WD_H + 1.16
    for sx in (-rlen / 2, rlen / 2):
        wm.box((ru + sx - 0.018, 0.90, WD_H), (ru + sx + 0.018, 0.94, rz + 0.02), STEEL, BRASS)
    wm.rod((ru - rlen / 2, 0.92, rz), (ru + rlen / 2, 0.92, rz), 0.018, STEEL, BRASS, sides=8)
    wm.solid((ru - rlen / 2, 0.52, WD_H), (ru + rlen / 2, 1.24, rz + 0.06))
    pt = wd.point(ru, 0.92, 0.0)
    hang_garment(num, float(pt[0]), float(pt[1]), SET_FRONT + rot_e, F + rz + 0.01, top_off)
# Solid apron across the whole display deck height (WD_H..1.50) behind the window so nobody climbs onto the display
wm.solid((WD_U0, WD_V0, WD_H), (WD_U1, WD_V1, 1.50))
# Register compact footprint slices along the diagonal deck so AABB checks stay tight
step_u = (WD_U1 - WD_U0) / 6.0
for k in range(6):
    u0 = WD_U0 + k * step_u
    wd.occupies((u0, WD_V0, 0), (u0 + step_u, WD_V1, 1.50))
wm.make()
# Potted plant resting cleanly on the right oak riser (ru=8.24, top=WD_H+0.20)
pl_pt = front_xy(8.52, 0.92)
prop(2194, float(pl_pt[0]), float(pl_pt[1]), 0, z=F + WD_H + 0.20 + 0.28, collide=False)

# ---------------------------------------------------------------------------------------------------- checkout counter
# Positioned cleanly on the north side, facing south (270) straight toward the front entrance
CTR_X, CTR_Y = 3.20, -1.96
cs = sets.Set(p, 'checkout counter', (CTR_X, CTR_Y, F), 270, 40)
cm = cs.mesh
# Navy paneled front base, oak top, kickplate
cm.box((-1.42, -0.34, 0.0), (1.42, 0.34, 0.88), PAINT, NAVY)
cm.box((-1.44, -0.36, 0.0), (1.44, 0.34, 0.10), PAINT, BRONZE)
for px in (-1.02, -0.34, 0.34, 1.02):
    cm.box((px - 0.28, -0.365, 0.16), (px + 0.28, -0.34, 0.78), PAINT, SLATE_BLUE)
cm.box((-1.48, -0.39, 0.88), (1.48, 0.38, 0.93), OAK_T, (232, 206, 166))
# Brass service bell, neatly stacked paper shopping bags, and folded flannel display on counter top
cm.rod((0.46, -0.18, 0.93), (0.46, -0.18, 0.985), 0.048, STEEL, BRASS, sides=10)
cm.rod((0.46, -0.18, 0.985), (0.46, -0.18, 1.00), 0.014, STEEL, BRASS, sides=8)
for i in range(3):
    cm.box((0.88 + i * 0.015, -0.20, 0.93 + i * 0.024), (1.14 + i * 0.015, 0.08, 0.952 + i * 0.024),
           PAINT, (226, 208, 174))
folded_stack(cm, -0.98, -0.06, 0.93, w=0.36, d=0.28, colours=(BURGUNDY, CREAM))
cs.mesh.solid((-1.48, -0.39, 0), (1.48, 0.38, 0.93))
cs.occupies((-1.48, -0.39, 0), (1.48, 0.38, 1.15))
cm.make()

# Antique brass mechanical crank cash register (facing 90 -> keys face north toward the clerk!)
sets.till(p, (CTR_X - 0.05, CTR_Y + 0.02, F + 0.93), 90, kind='brass', seed=43)
# Corded desk phone facing clerk + staff coffee mug
sets.telephone(p, (CTR_X + 0.72, CTR_Y + 0.14, F + 0.93), 90, (46, 56, 72))
sets.cup(p, (CTR_X - 0.62, CTR_Y + 0.22, F + 0.93), 90, CREAM, mug=True, seed=42)

# ---------------------------------------------------------------------------------------------------- changing corner & fitting area
# North-east corner, flush to east wall (x = 9.16) and north wall (y = -0.25), facing south (270)
cc = sets.changing_corner(p, (7.73, Y1, F), 270, width=2.86, behind=1.25, height=H - F,
                          wall=PAINT, colour=SALT, door_frame=OAK_T, clothes=(2374, 2396),
                          zone=True, floor=(-1.43, 1.43, 1.80), end='left', seed=45)

# Oak fitting bench along the east wall (south of changing corner free floor y = -3.40, north of sweater rack)
fb = sets.Set(p, 'fitting bench', (X1, -3.96, F), 180, 46)
fbm = fb.mesh
fbm.box((-0.50, -0.38, 0.42), (0.50, -0.02, 0.48), OAK_T, (226, 196, 154))
fbm.box((-0.46, -0.34, 0.36), (0.46, -0.06, 0.42), PAINT, NAVY)
for bx in (-0.42, 0.36):
    fbm.box((bx, -0.36, 0.0), (bx + 0.06, -0.04, 0.42), PAINT, NAVY)
# Navy cushion pad on top of bench
fbm.box((-0.44, -0.34, 0.48), (0.44, -0.06, 0.52), FABRIC_T, SLATE_BLUE, tile=0.4)
fbm.solid((-0.50, -0.38, 0), (0.50, 0, 0.52))
fb.occupies((-0.50, -0.38, 0), (0.50, 0, 0.60))
fbm.make()

# Brass-framed full-length mirror on the east wall right beside the changing corner doorway (flat, zero walkway intrusion!)
mir = sets.Set(p, 'fitting mirror', (X1 - 0.01, -2.65, F), 180, 47)
mm = mir.mesh
mm.box((-0.36, -0.04, 0.26), (0.36, 0.0, 1.94), STEEL, (168, 132, 68))
mm.face([(-0.30, -0.046, 0.32), (0.30, -0.046, 0.32), (0.30, -0.046, 1.88), (-0.30, -0.046, 1.88)],
        (0, -1, 0), PAINT, (194, 212, 224), light=1.18)
mm.face([(-0.24, -0.048, 0.38), (-0.12, -0.048, 1.82), (0.04, -0.048, 1.82), (-0.08, -0.048, 0.38)],
        (0, -1, 0), PAINT, (226, 236, 244), light=1.25)
mm.make()

# East wall apparel rack (south of fitting bench, clear of diagonal window display!)
oak_rail('east sweater rack', X1 - 0.28, -5.50, 180, length=1.82, rail_z=1.52,
         garments=((0.0, 2381, 0.398, 0),), seed=50)

# ---------------------------------------------------------------------------------------------------- west wall & north wall behind counter
# Custom oak apparel cubby shelving along the west party wall (y = -2.65..-0.75)
sh = sets.Set(p, 'west shelves', (X0, -1.70, F), 0, 52)
sm = sh.mesh
sm.box((-0.95, -0.38, 0.0), (0.95, -0.02, 0.10), PAINT, NAVY)
for sx in (-0.95, -0.32, 0.32, 0.95):
    sm.box((sx - 0.022, -0.36, 0.10), (sx + 0.022, -0.02, 1.94), OAK_T, (214, 180, 136))
for sz in (0.10, 0.54, 0.98, 1.44, 1.92):
    sm.box((-0.95, -0.38, sz), (0.95, -0.02, sz + 0.04), OAK_T, (226, 198, 158))
# Folded stacks of sweaters, shirts, and jeans neatly filling every cubby!
cubby_cols = (
    (NAVY, CREAM, (78, 108, 140)),
    (BURGUNDY, (222, 206, 178), FOREST),
    ((78, 108, 140), (194, 178, 148), NAVY),
)
for i, cx in enumerate((-0.635, 0.0, 0.635)):
    for j, sz in enumerate((0.14, 0.58, 1.02, 1.48)):
        cols = cubby_cols[(i + j) % len(cubby_cols)]
        folded_stack(sm, cx - 0.12, -0.20, sz, w=0.25, d=0.26, colours=cols[:2] if j == 3 else cols)
        folded_stack(sm, cx + 0.14, -0.20, sz, w=0.23, d=0.26, colours=tuple(reversed(cols[:2])))
sm.solid((-0.97, -0.40, 0), (0.97, 0, 1.96))
sh.occupies((-0.97, -0.40, 0), (0.97, 0, 1.98))
sm.make()

# Real folded trouser stack (2384) resting cleanly centered on the top shelf of the west cubby unit!
prop(2384, X0 + 0.32, -1.70, 0, z=F + 1.96 + 0.102, collide=False)

# North back wall apparel rack behind the clerk counter (y = -0.49, x = 2.00..4.40)
# 2374, 2399, 2389 hanger rods run along model X (rot_extra=0); 2390 runs along Y (rot_extra=90).
oak_rail('back wall rack', 3.20, Y1 - 0.24, 270, length=2.40, rail_z=1.52,
         garments=((-0.82, 2374, 0.484, 0), (-0.27, 2390, 0.508, 90), (0.27, 2399, 0.484, 0), (0.82, 2389, 0.469, 0)),
         seed=55)

# Potted coastal plant near north-west corner beside counter (clear of west shelves and counter!)
prop(2253, 1.18, -0.78, 0)

# ---------------------------------------------------------------------------------------------------- center sales floor displays
# Oak folded-denim & knitwear display table (clear of changing corner free zone y > -3.40 and wide aisles all around!)
dt = sets.Set(p, 'denim table', (4.85, -4.18, F), 270, 60)
dm = dt.mesh
dm.box((-0.72, -0.38, 0.76), (0.72, 0.38, 0.82), OAK_T, (230, 204, 164))
dm.box((-0.68, -0.34, 0.70), (0.68, 0.34, 0.76), PAINT, NAVY)
for lx in (-0.66, 0.60):
    for ly in (-0.32, 0.26):
        dm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.76), PAINT, NAVY)
dm.box((-0.62, -0.28, 0.22), (0.62, 0.28, 0.26), OAK_T, (214, 180, 136))
# Folded knitwear & denim stacks on tabletop and lower shelf (generous spacing, zero overlap)
folded_stack(dm, -0.46, -0.14, 0.82, w=0.32, colours=(NAVY, (78, 108, 140), CREAM))
folded_stack(dm, -0.46, 0.16, 0.82, w=0.32, colours=(BURGUNDY, CREAM, NAVY))
folded_stack(dm, 0.00, 0.12, 0.82, w=0.32, colours=(FOREST, (194, 178, 148), CREAM))
folded_stack(dm, 0.46, 0.12, 0.82, w=0.32, colours=((78, 108, 140), (194, 178, 148), NAVY))
folded_stack(dm, -0.34, 0.0, 0.26, colours=((78, 108, 140), NAVY))
folded_stack(dm, 0.34, 0.0, 0.26, colours=((194, 178, 148), BURGUNDY))
# Small table promotion card
dm.box((0.26, -0.26, 0.82), (0.60, -0.23, 1.00), PAINT, NAVY,
       faces={'y': dict(texture='bo_table_card', colour=(255, 255, 255), fit=True)})
dm.solid((-0.72, -0.38, 0), (0.72, 0.38, 0.82))
dt.occupies((-0.72, -0.38, 0), (0.72, 0.38, 1.04))
dm.make()

# Free-standing oak & brass denim rack in east-central bay (generous aisles from table, bench, window, and sweater rack!)
oak_rail('center denim rack', 7.20, -4.75, 270, length=1.60, rail_z=1.42, double=True,
         garments=((-0.40, 2382, 0.430, 90), (0.40, 2392, 0.398, 90)), seed=64)

# ---------------------------------------------------------------------------------------------------- signs, map, calendar, mat, lamps
def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 70)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.02, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


hang(3.20, Y1 - 0.005, F + 2.48, 270, 'bo_banner', 2.30, 0.72, 'banner')
hang(7.73, Y1 - 1.37, F + 2.38, 270, 'bo_fitting', 0.86, 0.34, 'fitting_sign')
hang(5.45, Y1 - 0.005, F + 1.72, 270, CAL_T, 0.50, 0.50, 'calendar')
hang(X0 + 0.005, -2.92, F + 1.56, 0, 'bo_hours', 0.44, 0.44, 'hours')

# Real San Fierro Bay & Bayside regional map framed on the back wall left of the counter
sets.picture(p, (1.18, Y1, F), 270, image=pictures.state_map((-2900, 1200), (-1500, 2600), (512, 384)),
             width=0.96, height=0.72, z=1.80, mount=0.035, frame=OAK_DARK)

# Woven navy entrance mat inside the double front doors (aligned to angled front wall!)
em = sets.Set(p, 'entrance mat', (float(P0[0]), float(P0[1]), F), SET_FRONT, 72)
em.mesh.face([(DOOR_L_HINGE + 0.08, WALL_V + 0.06, 0.006), (DOOR_R_HINGE - 0.08, WALL_V + 0.06, 0.006),
              (DOOR_R_HINGE - 0.08, WALL_V + 0.92, 0.006), (DOOR_L_HINGE + 0.08, WALL_V + 0.92, 0.006)],
             (0, 0, 1), MAT_T, fit=True)
em.mesh.make()

# Brass opal globe ceiling pendants centered neatly inside each timber-beam bay
for idx, (lx, ly) in enumerate(((1.14, -2.25), (3.14, -2.25), (5.18, -3.95), (7.68, -4.60))):
    sets.ceiling_lamps(p, (lx, ly, F), 270, H - F, rows=1, columns=1, style='globe', colour=(255, 244, 222), seed=80 + idx)

# ---------------------------------------------------------------------------------------------------- people (3-4 locals)
# Clerk stands behind checkout counter facing south (270) toward customers
CLERK = (3.20, -1.16)
PAY = (3.20, -2.82)
d_out = front_xy(DOOR_C_U, -1.60)
d_in = front_xy(DOOR_C_U, 1.65)
exit1 = front_xy(-14.0, -2.20)
exit2 = front_xy(26.0, -3.20)

NODES = [
    (float(d_out[0]), float(d_out[1])),      # 1: sidewalk outside door
    (float(d_in[0]), float(d_in[1])),        # 2: just inside entrance
    (3.20, -2.82),                           # 3: checkout counter pay spot
    (4.95, -2.95),                           # 4: central hub
    (6.25, -2.80),                           # 5: approaching fitting area
    (7.65, -2.55),                           # 6: outside changing corner
    (7.15, -3.70),                           # 7: east aisle by fitting bench & denim rack
]
LINKS = '1-2,2-3,2-4,3-4,4-5,5-6,5-7'
EXITS = [(float(exit1[0]), float(exit1[1])), (float(exit2[0]), float(exit2[1]))]
SPOTS = [(5, 270), (6, 90), (7, 180)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0_E, F - 0.3), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini += '''
[Indoor.TownBayside]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.TownBayside]
Center=%s
Radius=45
PickRadius=30
Max=1
Interval=25,50
Clerk=141, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=3, %.0f
''' % (box, ANGLE % 360, node(4.6, -3.4), *local(*CLERK, F + 1.0), turn(270), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(90))

# 2 local customers inside: one browsing the east sweater rack, one seated on the fitting bench facing west
CROWD = [
    (21, (8.05, -5.50), 0, 'COP_AMBIENT, Copbrowse_loop'),
    (216, (8.60, -3.96), 180, 'PED, SEAT_idle'),
]
p.ini += '\n[Crowd.TownBayside]\nRadius=45\nCenter=%s\n' % node(4.6, -3.4) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(*front_xy(DOOR_C_U, -2.5), F + 0.5)
p.opening((DOOR_L_HINGE + 0.03, 0.0, F), (DOOR_R_HINGE - 0.03, WALL_V, DOOR_TOP - 0.03), axis=1,
          degrees=FRONT_DEG, around=(float(P0[0]), float(P0[1]), 0.0))
# Register the clear glass transom above the double entrance doors as a real window opening
p.opening((DOOR_L_HINGE - 0.02, 0.0, DOOR_TOP + 0.04), (DOOR_R_HINGE + 0.02, WALL_V, DOOR_Z1 - 0.03), axis=1,
          degrees=FRONT_DEG, around=(float(P0[0]), float(P0[1]), 0.0))
p.opening((WU0, -0.05, WIN_SILL), (WU1, WALL_V + 0.05, WIN_HEAD), axis=1,
          degrees=FRONT_DEG, around=(float(P0[0]), float(P0[1]), 0.0))

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': tuple(front_xy(DOOR_C_U, 1.50)),
    'checkout counter': PAY,
    'behind counter': CLERK,
    'changing corner': (7.65, -2.55),
    'east sweater rack': (8.00, -5.50),
    'fitting bench': (7.90, -3.96),
    'west shelves': (1.15, -1.70),
    'denim table': (4.85, -3.35),
    'window display': (float(front_xy(6.75, 1.75)[0]), float(front_xy(6.75, 1.75)[1])),
}.items()}
p.goals['wardrobe'] = local(*cc.spot)

EYES = [local(*q) for q in (
    (*front_xy(DOOR_C_U, 1.6), F + 1.65),
    (3.20, -2.55, F + 1.65),
    (4.35, -3.10, F + 1.65),
    (1.25, -1.70, F + 1.65),
    (7.65, -2.55, F + 1.65),
    (7.73, -0.95, F + 1.65),
    (6.25, -4.90, F + 1.65),
    (8.00, -5.85, F + 1.65),
    (*front_xy(6.50, 1.80), F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front_eye = front_xy(4.80, -13.5)
    front_tgt = front_xy(4.80, 0.2)
    front = look((float(front_eye[0]), float(front_eye[1]), F + 2.1),
                 (float(front_tgt[0]), float(front_tgt[1]), F + 1.9), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((4.75, -3.65, 12.5), (4.75, -3.62, F), (1280, 800), 50, cut=B.position[2] + H - 0.25)
    above.save(os.path.join(folder, 'above.png'))
    i1_eye = front_xy(DOOR_C_U + 0.1, 1.15)
    inside_1 = look((float(i1_eye[0]), float(i1_eye[1]), F + 1.68), (5.20, -2.20, F + 1.15), (1280, 800), 80)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((8.55, -2.05, F + 1.72), (3.40, -3.90, F + 1.05), (1280, 800), 80)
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
