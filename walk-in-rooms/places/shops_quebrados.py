"""Red Rock Hardware in El Quebrados: the far-west stucco shop unit of des_nwtshop2.

A 1992 small-town desert hardware and general supply shop with a sealed warm-grey concrete slab floor,
full-height painted concrete-block walls, a honey-pine plank ceiling with cross-battens and green enamel warehouse
dish pendant lamps, a real clear display window showing tools, paint tins, a galvanized bucket, rope and a camping
lantern, a forest-green paneled service counter with pine top, retro register and Hank's 10mm socket note,
hardware and paint shelving, a center display island, a lumber/pipe rack, a repair workbench with a real game pegboard
tool wall and portable K-DST radio, concrete-mix sacks on a pallet, and a broom/shovel rack.

The painted door (des_door1) and display window (des_shopwin1) are cut cleanly to match the outside of des_nwtshop2.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('ShopsQuebrados', 'des_nwtshop2', (-1521, 2620), 101340, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of des_nwtshop2 (aligned with world axes, placed once in countryn_stream3.ipl):
# Ground/sidewalk (nw_bit_09) sits flat at world z = 54.836 -> local z = -2.609.
# Far-west stucco unit outer bounds: x = -15.023 to -9.4, y = -9.406 front, flat roof underside at z = 0.969.
F, H = -2.57, 0.68                  # 4 cm over the pavement; 3.25 m ceiling height (29 cm below roof)
X0, X1 = -14.78, -9.42              # inner faces of west exterior wall and east partition wall (5.36 m wide)
Y0, Y1 = -9.08, -1.68               # inner faces of south storefront wall and north back wall (7.40 m deep)

# Exact painted door and window bounds measured from des_nwtshop2:
# des_door1: x = -10.805 .. -9.883 (0.922 m wide), y = -8.969, z = -2.609 .. -0.469
# des_shopwin1: x = -13.117 .. -10.805 (2.312 m wide), y = -9.258, z = -1.758 .. -0.469
DOOR_RAW = (-10.805, -9.883, -0.469)
DOOR_CUT_X0, DOOR_CUT_X1 = -10.805, -9.855                  # >=2.5 cm past both jambs so zero coplanar flicker
DOOR_X0, DOOR_X1, DOOR_TOP = -10.775, -9.885, F + 2.065     # 0.89 x 2.065 clear opening -> 3.0 cm door overlap all sides
DOOR_C = (DOOR_X0 + DOOR_X1) / 2
WIN_RAW = (-13.117, -10.805, -1.758, -0.469)
WIN_X0, WIN_X1 = -13.117, -10.895                           # leaves a crisp 11.5 cm wood mullion beside the door
WIN_SILL, WIN_HEAD = -1.758, -0.469                         # sill 0.83 m above floor, height 1.29 m
WIN_GLASS = -9.31

# ---------------------------------------------------------------------------------------------------- textures
p.texture('toolwall1', like=('genintintcarint3', 'toolwall1'))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='georgiab'):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 32))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


CREAM = (242, 234, 214)
INK = (40, 32, 26)
FOREST = (32, 68, 44)        # classic 1992 desert hardware green
TERRA = (138, 48, 30)        # rich El Quebrados red-rock terracotta
MUSTARD = (188, 132, 32)
PINE_DARK = (96, 62, 38)
FRAME_COL = (42, 66, 50)
STEEL = sets.STEEL
DARK = sets.DARK

# Sealed warm-grey shop concrete floor (uses game concrete texture, no checkerboard)
FLOOR_T = 'concretenewb256'
FLOOR_COL = (224, 216, 202)

# Warm sand-cream plaster paint
paint = np.random.RandomState(22).normal(236, 3, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('rr_paint', Image.fromarray(np.clip(paint, 0, 255).astype(np.uint8)), plain=True)

# Honey-pine vertical beadboard / wood grain
rng = np.random.RandomState(23)
pine_arr = np.zeros((128, 128, 3), dtype=float)
pine_arr[:, :] = (176, 134, 86)
for x in range(0, 128, 16):
    pine_arr[:, x:x + 16] += rng.uniform(-9, 9)
    pine_arr[:, x:x + 1] -= 34
pine_arr += rng.normal(0, 4, (128, 128, 1))
PINE_T = p.texture('rr_pine', Image.fromarray(np.clip(pine_arr, 0, 255).astype(np.uint8)), plain=True)

# Dark ribbed rubber entrance mat
mat = Image.new('RGB', (64, 64), (58, 52, 46))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(36, 32, 28))
MAT_T = p.texture('rr_mat', mat, plain=True)

# Printed cement / desert-mix sack texture
sack = Image.new('RGB', (256, 256), (208, 192, 162))
s_arr = np.asarray(sack, float) + np.random.RandomState(24).normal(0, 8, (256, 256, 1))
sack = Image.fromarray(np.clip(s_arr, 0, 255).astype(np.uint8))
ds = ImageDraw.Draw(sack)
ds.rectangle((22, 48, 234, 208), outline=FOREST, width=6)
ds.rectangle((30, 56, 226, 98), fill=TERRA)
ds.text((128, 77), 'DESERT MIX', font=font(24, 'arialbd'), fill=CREAM, anchor='mm')
ds.text((128, 138), 'CONCRETE', font=font(30, 'arialbd'), fill=INK, anchor='mm')
ds.text((128, 178), 'QUICK-SET  50 LB', font=font(18, 'arialbd'), fill=FOREST, anchor='mm')
SACK_T = p.texture('rr_sack', sack)

# 1992 August wall calendar
cal = Image.new('RGB', (256, 256), (242, 238, 226))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 74), fill=TERRA)
dc.text((128, 28), 'EL QUEBRADOS', font=font(22, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 55), 'AUGUST 1992', font=font(18, 'arialbd'), fill=MUSTARD, anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=TERRA if i == 0 else FOREST, anchor='mm')
dc.line((10, 105, 246, 105), fill=(180, 174, 162), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 12:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=FOREST, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=PINE_DARK, width=4)
CAL_T = p.texture('rr_cal', cal)

# Hardware store signs (exterior fascia + interior wayfinding + one small joke note)
sign('rr_ext_sign', (1024, 256), FOREST, [
    (0.38, 'RED ROCK HARDWARE', .46, CREAM),
    (0.76, 'TOOLS  -  PAINT  -  PLUMBING  -  DESERT SUPPLY', .16, MUSTARD),
], border=CREAM, face='georgiab')
sign('rr_tools', (512, 128), FOREST, [(0.5, 'TOOLS & HARDWARE', .48, CREAM)], border=CREAM, face='georgiab')
sign('rr_repair', (512, 128), TERRA, [(0.5, 'REPAIRS & KEY CUTTING', .42, CREAM)], border=CREAM, face='georgiab')
sign('rr_hours', (256, 256), CREAM, [
    (0.18, 'OPEN', .22, FOREST),
    (0.42, 'Mon - Sat  7 - 6', .11, INK),
    (0.57, 'Sunday  9 - 3', .11, INK),
    (0.74, 'Keys cut while', .09, TERRA),
    (0.86, 'you wait.', .09, TERRA),
], border=FOREST, face='arialbd')
sign('rr_notice', (256, 256), (242, 236, 216), [
    (0.15, 'BULLETIN', .16, TERRA),
    (0.34, 'Fence posts in.', .10, INK),
    (0.50, 'Truck leaves Wed', .10, INK),
    (0.68, 'Ask at counter', .10, FOREST),
    (0.83, 'for pipe cutting.', .10, INK),
], border=PINE_DARK, face='arialbd')
sign('rr_joke', (256, 128), (246, 240, 218), [
    (0.20, 'LOANER TOOLS', .19, TERRA),
    (0.46, "Return Hank's 10mm", .16, INK),
    (0.67, 'socket please.', .16, INK),
    (0.86, 'Not mad. Just sad.', .13, FOREST),
], border=FOREST, face='arialbd')

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    # Full-height painted concrete-block wall (one material floor to ceiling, matching a rugged hardware shop)
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, sets.CINDER, (236, 228, 212), 0.85)
            z = max(z, g1)
    # Deep-green skirting board along the floor (ceiling set supplies the upper perimeter timber trim)
    for u0, u1 in zip(cuts, cuts[1:]):
        if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < F + 0.055 < h[3] for h in holes):
            v0, v1 = sorted((at, at + 0.02 * facing))
            low, high = ((v0, u0, F), (v1, u1, F + 0.11)) if axis == 0 else ((u0, v0, F), (u1, v1, F + 0.11))
            m.box(low, high, PAINT, FRAME_COL)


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


flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 2.2, colour=FLOOR_COL)
# Doorway threshold extends out to the sidewalk edge so zero slit shows between shop floor and pavement
flat(DOOR_X0, -9.395, DOOR_X1, Y0, F, True, FLOOR_T, 2.2, colour=FLOOR_COL)
m.solid((X0 - 0.24, -9.42, F - 0.14), (X1 + 0.10, Y1 + 0.10, F))

south_holes = [(DOOR_X0, DOOR_X1, F, DOOR_TOP), (WIN_X0, WIN_X1, WIN_SILL, WIN_HEAD)]
wall(1, Y0, X0, X1, 1, south_holes)
wall(1, Y1, X0, X1, -1)
wall(0, X0, Y0, Y1, 1)
wall(0, X1, Y0, Y1, -1)
solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(1, Y1, X0, X1, 1)
solid_wall(0, X0, Y0, Y1, -1)
solid_wall(0, X1, Y0, Y1, 1)
m.make()

# ---------------------------------------------------------------------------------------------------- windows & door
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def fbox(x0, x1, y0, y1, z0, z1, colour=FRAME_COL, solid=False, tex=PAINT, skip=''):
    frames.mesh.box((x0, y0, z0), (x1, y1, z1), tex, colour, solid=solid, skip=skip)


# Display window outer frame + slender vertical mullion divider (inset >=2 cm from cut edges to avoid coplanar faces)
fbox(WIN_X0 + 0.02, WIN_X1 - 0.02, WIN_GLASS - 0.04, WIN_GLASS + 0.04, WIN_SILL + 0.02, WIN_SILL + 0.06)
fbox(WIN_X0 + 0.02, WIN_X1 - 0.02, WIN_GLASS - 0.04, WIN_GLASS + 0.04, WIN_HEAD - 0.06, WIN_HEAD - 0.02)
fbox(WIN_X0 + 0.02, WIN_X0 + 0.06, WIN_GLASS - 0.04, WIN_GLASS + 0.04, WIN_SILL + 0.02, WIN_HEAD - 0.02)
fbox(WIN_X1 - 0.06, WIN_X1 - 0.02, WIN_GLASS - 0.04, WIN_GLASS + 0.04, WIN_SILL + 0.02, WIN_HEAD - 0.02)
mid_x = (WIN_X0 + WIN_X1) / 2
fbox(mid_x - 0.022, mid_x + 0.022, WIN_GLASS - 0.03, WIN_GLASS + 0.03, WIN_SILL + 0.02, WIN_HEAD - 0.02)
# Solid interior reveal sill inset cleanly inside Y0
fbox(WIN_X0 + 0.02, WIN_X1 - 0.02, WIN_GLASS + 0.02, Y0 + 0.06, WIN_SILL - 0.04, WIN_SILL + 0.015, colour=(222, 198, 164), tex=PINE_T)
# Door jamb and header panels tightly closing the reveal between cut opening and 0.90 x 2.065 clear opening.
# Outer hidden faces against des_nwtshop2's cut frame are skipped so zero faces share a plane with the building.
fbox(DOOR_CUT_X0, DOOR_X0, -9.38, Y0 - 0.02, F + 0.005, DOOR_RAW[2], solid=True, skip='xzZ')
fbox(DOOR_X1, DOOR_CUT_X1, -9.38, Y0 - 0.02, F + 0.005, DOOR_RAW[2], solid=True, skip='XzZ')
fbox(DOOR_CUT_X0, DOOR_CUT_X1, -9.38, Y0 - 0.02, DOOR_TOP, DOOR_RAW[2], solid=True, skip='xXZ')
# Seal top reveal gap right behind the stucco outer face (z = DOOR_TOP..DOOR_RAW[2])
fbox(DOOR_CUT_X0, DOOR_CUT_X1, -9.402, -9.375, DOOR_TOP, DOOR_RAW[2], solid=True, skip='xXZ')
frames.mesh.solid((DOOR_CUT_X0, -9.41, DOOR_RAW[2] - 0.03), (DOOR_CUT_X1, -9.32, DOOR_RAW[2] + 0.02))

glass.mesh.face(
    [(WIN_X0 + 0.055, WIN_GLASS, WIN_SILL + 0.055), (WIN_X1 - 0.055, WIN_GLASS, WIN_SILL + 0.055),
     (WIN_X1 - 0.055, WIN_GLASS, WIN_HEAD - 0.055), (WIN_X0 + 0.055, WIN_GLASS, WIN_HEAD - 0.055)],
    (0, 1, 0), 'a51_glass', (215, 224, 230), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)],
)
glass.mesh.solid((WIN_X0, WIN_GLASS - 0.02, WIN_SILL), (WIN_X1, WIN_GLASS + 0.02, WIN_HEAD))
frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging glass-panel shop door (0.95 x 2.10 m) positioned near outer face so it overlaps 3.0 cm left/right and 3.5 cm top!
front_door = p.door('shop_narrow', (DOOR_X0 - 0.030, -9.32, F), 0)

# Exterior timber fascia sign mounted cleanly on the bare stucco above the shingle awning
_sw, _sh, _sd = 3.68, 0.72, 0.05
_sv = np.array([
    [-_sw / 2, -_sd, 1.32], [_sw / 2, -_sd, 1.32], [_sw / 2, -_sd, 1.32 + _sh], [-_sw / 2, -_sd, 1.32 + _sh],
    [-_sw / 2, 0.005, 1.32], [_sw / 2, 0.005, 1.32], [_sw / 2, 0.005, 1.32 + _sh], [-_sw / 2, 0.005, 1.32 + _sh],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4],
                [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[0, -1, 0], [0, -1, 0], [0, -1, 0], [0, -1, 0], [0, 1, 0], [0, 1, 0], [0, 1, 0], [0, 1, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('rr_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT, (*FRAME_COL, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (-11.50, -9.42, 0.0))

# ---------------------------------------------------------------------------------------------------- cut des_nwtshop2
# Tight visual cuts preserve the sidewalk, awning, roof parapet, and neighboring unit completely.
vis_holes = [
    ((DOOR_CUT_X0, -9.43, -2.606), (DOOR_CUT_X1, Y0 + 0.02, DOOR_RAW[2])),
    ((WIN_X0, -9.43, WIN_SILL), (WIN_X1, Y0 + 0.02, WIN_HEAD)),
]
col_holes = [
    ((DOOR_CUT_X0, -9.46, -2.62), (DOOR_CUT_X1, Y0 + 0.02, DOOR_RAW[2] + 0.005)),
    ((WIN_X0, -9.46, WIN_SILL), (WIN_X1, Y0 + 0.02, WIN_HEAD)),
]
ROOM = ((X0 - 0.02, Y0 - 0.02, -2.605), (X1 + 0.02, Y1 + 0.02, 0.90))

parts = []
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)
parts.append(cut.frame((DOOR_CUT_X0, -9.406, -2.61), (DOOR_CUT_X1, Y0, DOOR_RAW[2]), 1, 'des_adobewall2', uv=0.25))
parts.append(cut.frame((WIN_X0, -9.406, WIN_SILL), (WIN_X1, Y0, WIN_HEAD), 1, 'des_adobewall2', uv=0.25))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def paint_can(mesh, cx, cy, z, r=0.078, h=0.19, label_col=TERRA):
    mesh.rod((cx, cy, z), (cx, cy, z + h), r, STEEL, (192, 196, 200), sides=10)
    mesh.rod((cx, cy, z + 0.02), (cx, cy, z + h - 0.02), r + 0.002, PAINT, label_col, sides=10)
    mesh.rod((cx, cy, z + h), (cx, cy, z + h + 0.014), r + 0.003, STEEL, (206, 210, 214), sides=10)


def toolbox(mesh, cx, cy, z, w=0.46, d=0.20, h=0.19, col=(144, 28, 24)):
    mesh.box((cx - w / 2, cy - d / 2, z), (cx + w / 2, cy + d / 2, z + h * 0.72), PAINT, col)
    mesh.box((cx - w / 2 - 0.005, cy - d / 2 - 0.005, z + h * 0.72), (cx + w / 2 + 0.005, cy + d / 2 + 0.005, z + h),
             PAINT, tuple(max(0, c - 18) for c in col))
    mesh.box((cx - 0.08, cy - 0.015, z + h), (cx + 0.08, cy + 0.015, z + h + 0.04), STEEL, (198, 202, 206))
    for lx in (-0.12, 0.12):
        mesh.box((cx + lx - 0.018, cy - d / 2 - 0.012, z + h * 0.58), (cx + lx + 0.018, cy - d / 2, z + h * 0.76), STEEL, (206, 210, 214))


def rope_coil(mesh, cx, cy, z, r=0.18, h=0.055, col=(192, 162, 108)):
    mesh.rod((cx, cy, z), (cx, cy, z + h), r, PAINT, col, sides=12)
    mesh.rod((cx, cy, z + h), (cx, cy, z + h + 0.008), r * 0.62, PAINT, (158, 128, 78), sides=10)
    mesh.rod((cx, cy, z + h + 0.008), (cx, cy, z + h + 0.014), r * 0.28, PAINT, (112, 86, 52), sides=8)


def bucket(mesh, cx, cy, z, r=0.14, h=0.28):
    mesh.rod((cx, cy, z), (cx, cy, z + h), r * 0.82, STEEL, (176, 182, 188), sides=10, end_radius=r)
    mesh.rod((cx, cy, z + h), (cx, cy, z + h + 0.012), r * 0.90, STEEL, (76, 80, 86), sides=10)


# ---------------------------------------------------------------------------------------------------- 1. display window plinth
# Solid enclosed display plinth (0.58 m high -> well below the 0.83 m window sill, above chair-seat height)
win_s = sets.Set(p, 'window display', (-12.00, Y0 + 0.30, F), 90, 10)
wm = win_s.mesh
wm.box((-0.96, -0.26, 0.0), (0.96, 0.26, 0.54), PINE_T, (206, 172, 128))
wm.box((-0.96, -0.275, 0.0), (0.96, 0.275, 0.09), PAINT, FRAME_COL)
wm.box((-0.98, -0.28, 0.54), (0.98, 0.28, 0.58), PINE_T, (226, 200, 162))
# Props on the window plinth (tallest is lantern top 0.80 m -> still 3 cm below 0.83 m sill!)
toolbox(wm, -0.56, 0.0, 0.58, w=0.44, d=0.20, h=0.17)
paint_can(wm, -0.14, -0.04, 0.58, r=0.075, h=0.17, label_col=TERRA)
paint_can(wm, 0.05, -0.03, 0.58, r=0.075, h=0.17, label_col=FOREST)
paint_can(wm, 0.23, -0.05, 0.58, r=0.075, h=0.15, label_col=MUSTARD)
bucket(wm, 0.48, 0.02, 0.58, r=0.13, h=0.21)
rope_coil(wm, 0.77, -0.02, 0.58, r=0.15, h=0.06)
# Brass camping lantern
wm.rod((-0.82, 0.02, 0.58), (-0.82, 0.02, 0.64), 0.062, STEEL, (198, 152, 62), sides=10)
wm.rod((-0.82, 0.02, 0.64), (-0.82, 0.02, 0.76), 0.048, PAINT, (252, 232, 168), sides=10)
wm.rod((-0.82, 0.02, 0.76), (-0.82, 0.02, 0.80), 0.068, STEEL, (198, 152, 62), sides=10, end_radius=0.032)
wm.solid((-0.98, -0.28, 0), (0.98, 0.28, 0.78))
win_s.occupies((-0.98, -0.28, 0), (0.98, 0.28, 0.82))
wm.make()

# ---------------------------------------------------------------------------------------------------- 2. service counter (east wall)
# Counter runs N-S along east side: x = -11.09 .. -10.37, y = -6.05 .. -3.35 (2.70 m long).
# Clerk aisle between counter back (-10.37) and east wall (-9.42) is 0.95 m clear!
# With facing=180: Set local -y is WEST (customer side), +y is EAST (clerk side), +x is SOUTH, -x is NORTH.
CTR_X, CTR_Y = -10.73, -4.70
cs = sets.Set(p, 'service counter', (CTR_X, CTR_Y, F), 180, 20)
cm = cs.mesh
cm.box((-1.35, -0.35, 0.0), (1.35, 0.34, 0.87), PAINT, FOREST)
cm.box((-1.35, -0.365, 0.0), (1.35, -0.345, 0.11), PAINT, (34, 48, 38))
for u in (-0.98, -0.32, 0.32, 0.98):
    cm.box((u - 0.28, -0.365, 0.17), (u + 0.28, -0.345, 0.79), PAINT, (46, 86, 58))
cm.box((-1.39, -0.39, 0.87), (1.39, 0.38, 0.92), PINE_T, (232, 208, 170))
# Customer-side items: service bell, stacked brown paper bags, notepad, and Hank's 10mm socket joke note
cm.rod((-0.38, -0.18, 0.92), (-0.38, -0.18, 0.975), 0.048, STEEL, (214, 178, 86), sides=10)
cm.rod((-0.38, -0.18, 0.975), (-0.38, -0.18, 0.99), 0.014, STEEL, (226, 192, 98), sides=8)
for i in range(3):
    cm.box((0.56 + i * 0.015, -0.20, 0.92 + i * 0.024), (0.84 + i * 0.015, 0.06, 0.942 + i * 0.024), PAINT, (214, 190, 152))
paint_can(cm, 1.08, -0.12, 0.92, r=0.072, h=0.18, label_col=TERRA)
paint_can(cm, 1.18, 0.10, 0.92, r=0.072, h=0.18, label_col=FOREST)
# Standing note by the till facing west (toward customers)
cm.box((-0.18, -0.29, 0.92), (0.14, -0.265, 1.12), PAINT, FRAME_COL,
       faces={'y': dict(texture='rr_joke', colour=(255, 255, 255), fit=True)})
# Open clerk back shelf for receipt pad & extra tape
cm.box((-1.25, -0.05, 0.42), (1.25, 0.30, 0.45), PINE_T, (196, 162, 118))
cm.solid((-1.37, -0.37, 0), (1.37, 0.36, 0.92))
cs.occupies((-1.37, -0.37, 0), (1.37, 0.36, 1.14))
cm.make()

# Compact 1992 retro cash register (keys face east / +x toward the clerk)
sets.till(p, (CTR_X + 0.04, CTR_Y + 0.72, F + 0.92), 0, kind='retro', seed=21)

# Slim wall-mounted paint shelf behind the counter on the east wall (high at z = F + 1.48 m so clerk walks freely below!)
ks = sets.Set(p, 'clerk wall shelf', (X1, -4.70, F), 180, 22)
km = ks.mesh
km.box((-1.05, -0.24, 1.46), (1.05, -0.01, 1.50), PINE_T, (214, 180, 134))
for bx in (-0.82, 0.82):
    km.box((bx - 0.025, -0.22, 1.32), (bx + 0.025, -0.01, 1.46), STEEL, (68, 72, 76))
for i, (lx, col) in enumerate(((-0.78, TERRA), (-0.54, FOREST), (-0.30, MUSTARD), (0.04, (92, 128, 152)),
                               (0.28, (232, 226, 210)), (0.56, TERRA), (0.80, FOREST))):
    paint_can(km, lx, -0.13, 1.50, r=0.072, h=0.18 + (i % 2) * 0.02, label_col=col)
km.make()

# ---------------------------------------------------------------------------------------------------- 3. west wall shelves & cement pallet
sets.shelves(p, (X0, -4.60, F), 0, units=3, levels=4, height=2.02, goods=('tools', 'paint', 'cleaning'),
             frame=PINE_T, colour=(196, 162, 118), seed=31)

# Timber pallet with stacked desert-mix concrete sacks in front-west corner (clear of front window!)
# With facing=0: Set local -y is +x (east, INTO the room!), local +x is +y (north).
sacks = sets.Set(p, 'cement sacks', (X0, -7.25, F), 0, 32)
sm = sacks.mesh
sm.box((-0.68, -0.72, 0.0), (0.68, -0.04, 0.10), PINE_T, (176, 138, 96))
for row, z in enumerate((0.10, 0.32, 0.54)):
    for sx in (-0.34, 0.32):
        off = 0.03 if row % 2 else -0.02
        sm.box((sx - 0.28 + off, -0.66, z), (sx + 0.28 + off, -0.10, z + 0.21), SACK_T, (255, 255, 255), fit=True)
sm.solid((-0.68, -0.72, 0), (0.68, -0.04, 0.76))
sacks.occupies((-0.68, -0.72, 0), (0.68, -0.04, 0.85))
sm.make()

# ---------------------------------------------------------------------------------------------------- 4. center display island
# Centered at (-12.66, -4.60), facing=0 so its 2.00 m length runs NORTH-SOUTH!
# West aisle: -14.36 .. -13.06 = 1.30 m clear! East aisle: -12.26 .. -11.09 = 1.17 m clear!
island = sets.Set(p, 'display island', (-12.66, -4.60, F), 0, 40)
im = island.mesh
im.box((-1.00, -0.40, 0.76), (1.00, 0.40, 0.82), PINE_T, (226, 200, 162))
for lx in (-0.94, 0.88):
    for ly in (-0.34, 0.28):
        im.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.76), PAINT, PINE_DARK)
im.box((-0.92, -0.32, 0.20), (0.92, 0.32, 0.24), PINE_T, (198, 166, 122))
# Lower shelf stock (kraft cardboard boxes with tape strips & galvanized bucket)
im.box((-0.78, -0.22, 0.24), (-0.32, 0.22, 0.56), PAINT, (164, 124, 78))
im.box((-0.78, -0.04, 0.56), (-0.32, 0.04, 0.568), PAINT, (198, 174, 130))
im.box((-0.22, -0.22, 0.24), (0.20, 0.22, 0.50), PAINT, (148, 112, 70))
im.box((-0.22, -0.04, 0.50), (0.20, 0.04, 0.508), PAINT, (196, 172, 128))
bucket(im, 0.56, 0.0, 0.24, r=0.14, h=0.28)
# Tabletop stock: red toolbox, paint cans, rope coils, wooden hardware crate
toolbox(im, -0.62, -0.04, 0.82, w=0.46, d=0.21, h=0.19, col=(144, 28, 24))
paint_can(im, -0.14, -0.16, 0.82, r=0.075, h=0.19, label_col=FOREST)
paint_can(im, 0.05, -0.14, 0.82, r=0.075, h=0.19, label_col=MUSTARD)
paint_can(im, -0.05, 0.07, 0.82, r=0.075, h=0.19, label_col=TERRA)
rope_coil(im, 0.44, -0.04, 0.82, r=0.18, h=0.065)
rope_coil(im, 0.44, -0.04, 0.899, r=0.15, h=0.055, col=(168, 136, 84))
im.box((0.68, -0.24, 0.82), (0.92, 0.24, 0.98), PINE_T, (176, 136, 92))
im.solid((-1.00, -0.40, 0), (1.00, 0.40, 0.98))
island.occupies((-1.00, -0.40, 0), (1.00, 0.40, 1.05))
im.make()

# ---------------------------------------------------------------------------------------------------- 5. north back wall (repair bench + lumber/pipe rack + crates)
# With facing=270: Set local -y points SOUTH (INTO the room!), local +y points NORTH (into the back wall).
# Repair workbench with real game pegboard toolwall1 above it, bench vise, red bolt-drawer box & portable K-DST radio
bench = sets.Set(p, 'repair bench', (-12.25, Y1, F), 270, 50)
bm = bench.mesh
bm.box((-1.02, -0.58, 0.82), (1.02, -0.02, 0.87), PINE_T, (220, 192, 152))
for lx in (-0.96, 0.90):
    bm.box((lx, -0.54, 0.0), (lx + 0.06, -0.04, 0.82), PAINT, PINE_DARK)
bm.box((-0.94, -0.50, 0.22), (0.94, -0.08, 0.26), PINE_T, (194, 160, 118))
# Lower shelf bins under the bench
bm.box((-0.82, -0.46, 0.26), (-0.32, -0.10, 0.56), PAINT, (158, 118, 74))
bm.box((-0.20, -0.44, 0.26), (0.28, -0.10, 0.50), PAINT, (142, 108, 68))
bucket(bm, 0.62, -0.28, 0.26, r=0.13, h=0.26)
# Real game pegboard toolwall1 mounted cleanly against the back wall above the bench (lowercase 'y' = -y = south!)
bm.box((-0.94, -0.055, 0.96), (0.94, -0.01, 1.88), PAINT, PINE_DARK,
       faces={'y': dict(texture='toolwall1', colour=(255, 255, 255), fit=True)})
# Red steel small-parts bolt cabinet on east end of bench (local -x is east)
bm.box((-0.92, -0.30, 0.87), (-0.42, -0.08, 1.24), PAINT, (144, 30, 26))
for rz in (0.93, 1.02, 1.11, 1.19):
    for rx in (-0.82, -0.62):
        bm.box((rx - 0.07, -0.315, rz - 0.03), (rx + 0.07, -0.295, rz + 0.025), STEEL, (198, 202, 206))
# Bench vise on west front edge (local +x is west)
bm.box((0.56, -0.52, 0.87), (0.74, -0.34, 0.94), STEEL, (68, 82, 96))
bm.box((0.58, -0.54, 0.94), (0.72, -0.48, 1.04), STEEL, (58, 68, 78))
bm.rod((0.65, -0.62, 0.98), (0.65, -0.54, 0.98), 0.012, STEEL, (196, 200, 204), sides=6)
# Vintage 1992 portable radio playing K-DST on the center of the bench
bm.box((-0.24, -0.30, 0.87), (0.14, -0.14, 1.08), PAINT, (52, 48, 44))
bm.box((-0.22, -0.312, 0.89), (-0.06, -0.295, 1.04), STEEL, (34, 36, 38))      # speaker grille
bm.box((-0.02, -0.312, 0.98), (0.12, -0.295, 1.04), PAINT, (226, 212, 162))   # tuning dial
bm.rod((0.08, -0.18, 1.08), (0.18, -0.18, 1.40), 0.008, STEEL, (198, 202, 206), sides=6)  # antenna
# Green metal toolbox next to radio
toolbox(bm, 0.28, -0.22, 0.87, w=0.34, d=0.16, h=0.15, col=FOREST)
bm.solid((-1.02, -0.58, 0), (1.02, 0.0, 0.87))
bench.occupies((-1.02, -0.58, 0), (1.02, 0.0, 1.92))
bm.make()

# Vertical lumber & copper-pipe rack in north-west corner
lumber = sets.Set(p, 'lumber rack', (-14.12, Y1, F), 270, 52)
lm = lumber.mesh
lm.box((-0.56, -0.44, 0.0), (0.56, -0.02, 0.08), PINE_T, (172, 134, 92))
lm.box((-0.56, -0.44, 0.08), (-0.50, -0.02, 1.12), PINE_T, (162, 124, 82))
lm.box((0.50, -0.44, 0.08), (0.56, -0.02, 1.12), PINE_T, (162, 124, 82))
lm.box((-0.50, -0.44, 0.96), (0.50, -0.38, 1.04), PINE_T, (176, 138, 96))
# Upright pine planks
for i, lx in enumerate((-0.40, -0.26, -0.12, 0.02)):
    lm.box((lx - 0.05, -0.14, 0.08), (lx + 0.05, -0.08, 2.15 + (i % 2) * 0.20), PINE_T, (218 - i * 8, 184 - i * 6, 136))
# Upright copper & galvanized pipes
for i, (lx, col) in enumerate(((0.18, (186, 108, 66)), (0.28, (186, 108, 66)), (0.39, (166, 174, 182)))):
    lm.rod((lx, -0.22, 0.08), (lx, -0.22, 2.25 - i * 0.12), 0.024, STEEL, col, sides=8)
lm.solid((-0.56, -0.44, 0), (0.56, 0.0, 1.12))
lumber.occupies((-0.56, -0.44, 0), (0.56, 0.0, 2.40))
lm.make()

# Stacked cardboard delivery boxes on the north-east wall (clear of clerk entrance gap!)
boxes = sets.Set(p, 'stock boxes', (-10.18, Y1, F), 270, 53)
xb = boxes.mesh
xb.box((-0.52, -0.46, 0.0), (0.0, -0.04, 0.42), PAINT, (164, 124, 78))
xb.box((-0.46, -0.42, 0.42), (-0.04, -0.06, 0.76), PAINT, (180, 142, 94))
xb.box((0.04, -0.44, 0.0), (0.52, -0.06, 0.36), PAINT, (150, 112, 70))
xb.box((0.08, -0.40, 0.36), (0.46, -0.08, 0.68), PAINT, (172, 134, 88))
xb.solid((-0.52, -0.46, 0), (0.52, 0.0, 0.76))
boxes.occupies((-0.52, -0.46, 0), (0.52, 0.0, 0.80))
xb.make()

# ---------------------------------------------------------------------------------------------------- 6. east front corner (handle-tool rack + plant)
# Wooden broom/shovel/rake rack along south-east wall (y = -7.05, clear of door arc at y = -8.37!)
rack = sets.Set(p, 'handle tool rack', (X1, -7.05, F), 180, 60)
rm = rack.mesh
rm.box((-0.52, -0.30, 0.0), (0.52, -0.02, 0.07), PINE_T, (168, 130, 88))
rm.box((-0.52, -0.30, 0.07), (-0.46, -0.02, 0.92), PINE_T, (158, 120, 78))
rm.box((0.46, -0.30, 0.07), (0.52, -0.02, 0.92), PINE_T, (158, 120, 78))
rm.box((-0.46, -0.30, 0.84), (0.46, -0.24, 0.90), PINE_T, (172, 134, 92))
for lx in (-0.32, -0.10, 0.12, 0.32):
    rm.rod((lx, -0.16, 0.07), (lx, -0.16, 1.54), 0.018, PINE_T, (206, 170, 120), sides=6)
# Shovel blades / broom head
rm.box((-0.40, -0.22, 0.07), (-0.24, -0.10, 0.32), STEEL, (124, 128, 134))
rm.box((-0.18, -0.20, 0.07), (-0.02, -0.12, 0.30), STEEL, (132, 136, 142))
rm.box((0.02, -0.22, 0.07), (0.22, -0.10, 0.22), PAINT, (186, 152, 82))      # push broom bristles
rm.box((0.24, -0.20, 0.07), (0.40, -0.12, 0.16), STEEL, (112, 116, 122))     # garden rake head
rm.solid((-0.52, -0.30, 0), (0.52, 0.0, 0.92))
rack.occupies((-0.52, -0.30, 0), (0.52, 0.0, 1.60))
rm.make()

# Small potted plant tucked cleanly in the front-west corner beside the cement pallet & window bench
prop(2253, -13.95, -8.52, 0)

# ---------------------------------------------------------------------------------------------------- 7. signs, map, calendar, mat, lamps
def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 16)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.02, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


hang(X0 + 0.005, -4.60, F + 2.52, 0, 'rr_tools', 1.48, 0.36, 'tools_sign')
hang(-12.25, Y1 - 0.005, F + 2.38, 270, 'rr_repair', 1.56, 0.38, 'repair_sign')
hang(X1 - 0.005, -8.08, F + 1.58, 180, 'rr_hours', 0.44, 0.44, 'hours')
hang(X0 + 0.005, -6.58, F + 1.58, 0, 'rr_notice', 0.44, 0.44, 'notice', tilt=-2)
hang(X1 - 0.005, -2.55, F + 1.62, 180, CAL_T, 0.50, 0.50, 'calendar')
sets.picture(p, (X1, -6.45, F), 180,
             image=pictures.state_map((-1900, 2200), (-1100, 2900), (512, 384)),
             width=0.92, height=0.68, z=1.74, mount=0.032, frame=PINE_DARK)

mats = sets.Set(p, 'doormat', (0, 0, 0), 270, 70)
mats.mesh.face([(DOOR_C - 0.52, Y0 + 0.04, F + 0.005), (DOOR_C + 0.52, Y0 + 0.04, F + 0.005),
                (DOOR_C + 0.52, Y0 + 0.78, F + 0.005), (DOOR_C - 0.52, Y0 + 0.78, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

sets.ceiling(p, (X0, Y0), (X1, Y1), H, style='boards', colour=(228, 212, 186), seed=27)
sets.ceiling_lamps(p, (-12.10, -5.30, F), 270, H - F, rows=2, columns=2, spacing=(2.6, 3.2),
                   style='dish', colour=(255, 240, 200), seed=28)

# ---------------------------------------------------------------------------------------------------- 8. music (K-DST radio on workbench)
# El Quebrados already has Master Sounds 98.3 (BarberQuebrados) and WCTR (RoadsideQuebrados), so we use K-DST.
music.add(p, 'radio', (-12.20, Y1 - 0.34, F + 0.98), 'K-DST', hours=(8, 19), volume=0.35, reach=10)

# ---------------------------------------------------------------------------------------------------- 9. people (clerk + shoppers + 1 regular)
CLERK = (-9.88, -4.02)
PAY = (-11.65, -4.02)
NODES = [
    (DOOR_C, -11.30),      # 1: street sidewalk outside door
    (DOOR_C, -7.85),       # 2: just inside door
    (-11.65, -7.20),       # 3: vestibule
    (-11.65, -5.50),       # 4: south end of counter aisle
    (-11.65, -4.02),       # 5: checkout spot
    (-11.65, -3.12),       # 6: north aisle by bench
    (-13.65, -4.60),       # 7: west shelf aisle
    (-13.55, -6.55),       # 8: south-west near sacks & window
    (-13.65, -3.12),       # 9: north-west aisle clear of display island
]
LINKS = '1-2,2-3,3-4,4-5,5-6,3-8,8-7,7-9,9-6'
EXITS = [(-22.0, -11.30), (3.5, -11.30)]
SPOTS = [(5, 0), (7, 180), (6, 90), (8, 180)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.4), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.ShopsQuebrados]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.ShopsQuebrados]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,45
Clerk=161, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=5, %.0f
''' % (box, ANGLE % 360, node(-12.1, -5.3), *local(*CLERK, F + 1.0), turn(180), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(0))

CROWD = [
    (158, (-12.25, -2.56), 90, 'COP_AMBIENT, Copbrowse_loop'),
]
p.ini += '\n[Crowd.ShopsQuebrados]\nRadius=45\nCenter=%s\n' % node(-12.1, -5.3) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(DOOR_C, -11.80, F + 0.4)
p.opening((DOOR_X0, -9.406, F), (DOOR_X1, Y0, DOOR_TOP), axis=1)
p.opening((WIN_X0, -9.406, WIN_SILL), (WIN_X1, Y0, WIN_HEAD), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'door inside': (DOOR_C, -7.85),
    'checkout': PAY,
    'behind counter': CLERK,
    'west shelves': (-13.65, -4.60),
    'repair bench': (-12.25, -2.85),
    'lumber rack': (-13.65, -2.75),
    'cement sacks': (-13.50, -7.15),
    'window display': (-12.00, -7.90),
    'broom rack': (-10.25, -7.05),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_C, -7.85, F + 1.65),
    (-11.65, -6.50, F + 1.65),
    (-11.65, -4.20, F + 1.65),
    (-11.65, -2.75, F + 1.65),
    (-13.65, -4.60, F + 1.65),
    (-13.65, -7.00, F + 1.65),
    (-12.20, -7.65, F + 1.65),
    (-9.88, -4.02, F + 1.65),
    (-9.88, -5.20, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-11.3, -20.6, F + 2.0), (-11.7, -9.2, F + 1.8), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-12.1, -5.38, F + 13.5), (-12.1, -5.35, F), (1280, 800), 50, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-10.45, -8.35, F + 1.65), (-12.55, -3.20, F + 1.15), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-14.15, -2.25, F + 1.68), (-10.85, -6.70, F + 1.05), (1280, 800), 82)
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
