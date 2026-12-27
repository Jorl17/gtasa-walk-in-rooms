"""Payasadas General Store: the grey clapboard shop unit of des_ntshop5_ in Las Payasadas, Bone County (1992).

An ordinary desert village general store with worn beige linoleum, sun-faded plaster walls above sage-grey wainscoting,
a pitched plank ceiling with dark timber tie beams, a plain wooden counter with a vintage register, grocery shelves,
a low center gondola, burlap animal feed sacks on pallets, a small hardware/tools and paint corner, one old fridge,
and wooden produce crates. Both street doors (north main street and south yard) and both front windows are real and cut
cleanly to match the outside of des_ntshop5_.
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

p = Place('StorePayasadas', 'des_ntshop5_', (-280, 2682), 102760, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Move the overlapping desert oak tree (trunk at local 9.87, -3.41) south into the yard so its wide canopy clears
# the grey clapboard building and back doorway cleanly (with zero foliage inside the store).
p.move('sm_veg_tree4', (-278.96875, 2679.0234375), (-1.2, -6.6, 0.0))

# Frame of des_ntshop5_ (aligned with world axes):
# East grey clapboard unit: outer x = 12.828 to 21.828 (9.00 m), y = -2.914 to 9.086 (12.00 m).
# Ground (n_bit_09) peaks at z = 0.031 under the footprint; old building base is z = 0.047.
# F = 0.10 gives >= 6.9 cm above the ground and >= 5.3 cm above the old building floor everywhere.
F = 0.10
X0, X1 = 13.02, 21.64            # inner faces of west and east walls (8.62 m wide)
Y0, Y1 = -2.68, 8.76             # inner faces of south and north walls (11.44 m deep)
OUT_X0, OUT_X1 = 12.828, 21.828
OUT_Y0, OUT_Y1 = -2.914, 9.086
RIDGE_X = 17.328
H_EAVE, H_RIDGE = 2.66, 4.46     # safely under the shingled gable roof (eave 2.68 -> 2.76 at X0/X1, ridge 4.633)

# Exact painted door and window bounds measured from des_ntshop5_:
# Front door (des_adobedoor1): x = 16.711..17.672, y = 8.883, z = 0.047..2.016 (head raised to match window head 2.195)
DOOR_F_RAW = (16.711, 17.672, 2.195)
DOOR_F_C = 17.19
DOOR_F = (DOOR_F_C - 0.445, DOOR_F_C + 0.445, F + 2.07)   # 0.89 x 2.07 clear opening

# Back door (des_backdoor1): x = 14.000..14.867, y = -2.914, z = 0.047..2.016 (widened slightly for 3 cm solid frame)
DOOR_B_RAW = (13.955, 14.905, 2.205)
DOOR_B_C = 14.43
DOOR_B = (DOOR_B_C - 0.445, DOOR_B_C + 0.445, F + 2.07)   # 0.89 x 2.07 clear opening

# Front windows (des_creamshopwin) on north wall (y = 8.938):
SILL, HEAD = 0.664, 2.195
NORTH_WINDOWS = ((14.047, 15.781), (18.625, 20.438))
NORTH_GLASS = 8.94

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='arialbd'):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    rng_s = np.random.RandomState(len(name) * 17)
    arr = np.asarray(img, float) + rng_s.normal(0, 3.5, (h, w, 1))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 32))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


CREAM = (232, 224, 204)
OFF_WHITE = (224, 220, 208)
INK = (46, 38, 30)
RUST = (132, 62, 42)
SAGE = (102, 114, 96)         # sun-faded olive/sage wainscoting & trim
SAGE_DARK = (70, 78, 66)
WOOD_DARK = (96, 72, 48)
WOOD_WORN = (146, 114, 78)
STEEL = sets.STEEL

# Worn beige/warm-grey scuffed desert linoleum tile floor (light enough never to read as dirt)
floor_img = Image.new('RGB', (128, 128), (196, 186, 166))
df = ImageDraw.Draw(floor_img)
df.rectangle((0, 0, 63, 63), fill=(182, 174, 156))
df.rectangle((64, 64, 127, 127), fill=(182, 174, 156))
for g in (0, 63, 64, 127):
    df.line((0, g, 127, g), fill=(142, 134, 118))
    df.line((g, 0, g, 127), fill=(142, 134, 118))
f_rng = np.random.RandomState(21)
f_arr = np.asarray(floor_img, float) + f_rng.normal(0, 6.5, (128, 128, 1))
FLOOR_T = p.texture('st_floor', Image.fromarray(np.clip(f_arr, 0, 255).astype(np.uint8)), plain=True)

# Sun-faded cream-tan plaster paint
paint_arr = np.random.RandomState(22).normal(224, 4.5, (64, 64, 1)).repeat(3, 2)
paint_arr[:, :, 1] *= 0.97
paint_arr[:, :, 2] *= 0.89
PAINT = p.texture('st_paint', Image.fromarray(np.clip(paint_arr, 0, 255).astype(np.uint8)), plain=True)

# Weathered vertical pine beadboard wainscoting
rng_w = np.random.RandomState(23)
w_arr = np.full((128, 128, 3), (128.0, 132.0, 116.0))
for x in range(0, 128, 16):
    w_arr[:, x:x + 16] += rng_w.uniform(-8, 8)
    w_arr[:, x:x + 1] -= 30
w_arr += rng_w.normal(0, 4.5, (128, 128, 1))
WAIN_T = p.texture('st_wain', Image.fromarray(np.clip(w_arr, 0, 255).astype(np.uint8)), plain=True)

# Plain weathered pine wood (ceiling planks, counter, pallets, beams)
rng_p = np.random.RandomState(24)
p_arr = np.full((128, 128, 3), (168.0, 136.0, 96.0))
for y in range(0, 128, 16):
    p_arr[y:y + 16, :] += rng_p.uniform(-10, 10)
    p_arr[y:y + 1, :] -= 34
p_arr += rng_p.normal(0, 5, (128, 128, 1))
PINE_T = p.texture('st_pine', Image.fromarray(np.clip(p_arr, 0, 255).astype(np.uint8)), plain=True)

# Ribbed dark brown rubber doormat
mat = Image.new('RGB', (64, 64), (78, 62, 48))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(48, 36, 28))
MAT_T = p.texture('st_mat', mat, plain=True)


# Burlap animal feed sack textures (plain, no real brands)
def make_sack(tex_name, title, subtitle, weight, accent):
    img = Image.new('RGB', (256, 256), (198, 178, 138))
    arr = np.asarray(img, float) + np.random.RandomState(len(tex_name) * 13).normal(0, 10, (256, 256, 1))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    ds = ImageDraw.Draw(img)
    ds.rectangle((22, 46, 234, 210), outline=accent, width=6)
    ds.line((34, 72, 222, 72), fill=accent, width=3)
    ds.line((34, 184, 222, 184), fill=accent, width=3)
    ds.text((128, 104), title, font=font(28, 'arialbd'), fill=INK, anchor='mm')
    ds.text((128, 144), subtitle, font=font(36, 'arialbd'), fill=accent, anchor='mm')
    ds.text((128, 198), weight, font=font(18, 'arialbd'), fill=INK, anchor='mm')
    return p.texture(tex_name, img)


FEED_1 = make_sack('st_feed1', 'BONE COUNTY', 'CHICKEN FEED', '50 LB NET', RUST)
FEED_2 = make_sack('st_feed2', 'DESERT VALLEY', 'HORSE & MULE', '50 LB NET', SAGE_DARK)

# Plain 1992 Las Payasadas wall calendar (August 1992 started Saturday)
cal = Image.new('RGB', (256, 256), (236, 230, 216))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 72), fill=SAGE_DARK)
dc.text((128, 28), 'LAS PAYASADAS', font=font(21, 'arialbd'), fill=CREAM, anchor='mm')
dc.text((128, 54), 'AUGUST 1992', font=font(18, 'arialbd'), fill=(228, 206, 140), anchor='mm')
for i, ch in enumerate(('S', 'M', 'T', 'W', 'T', 'F', 'S')):
    dc.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=RUST if i == 0 else SAGE_DARK, anchor='mm')
dc.line((10, 105, 246, 105), fill=(170, 164, 152), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 12:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=RUST, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=WOOD_DARK, width=4)
CAL_T = p.texture('st_cal', cal)

# Signs (plain, weathered desert general store — zero real brands)
sign('st_ext_sign', (512, 128), (222, 214, 194), [
    (0.37, 'PAYASADAS GENERAL STORE', .36, INK),
    (0.74, 'GROCERIES  -  FEED  -  HARDWARE', .19, RUST),
], border=WOOD_DARK, face='arialbd')
sign('st_groceries', (512, 128), SAGE_DARK, [(0.5, 'GROCERIES & TINS', .46, CREAM)], border=CREAM)
sign('st_tools', (512, 128), (82, 74, 62), [(0.5, 'TOOLS & PAINT', .48, CREAM)], border=CREAM)
sign('st_feed', (512, 128), RUST, [(0.5, 'ANIMAL FEED', .50, CREAM)], border=CREAM)
sign('st_hours', (256, 256), CREAM, [
    (0.18, 'OPEN', .22, SAGE_DARK),
    (0.42, 'Mon - Sat  7 - 7', .11, INK),
    (0.58, 'Sunday  8 - 3', .11, INK),
    (0.77, 'No shirt, no shoes,', .085, RUST),
    (0.88, 'no service.', .085, RUST),
], border=WOOD_DARK)
sign('st_notice', (256, 256), (234, 226, 206), [
    (0.15, 'NOTICE BOARD', .13, SAGE_DARK),
    (0.36, 'Truck for sale - $900', .095, INK),
    (0.50, 'Ask Ray at counter', .085, INK),
    (0.69, 'Fresh hay bales:', .095, RUST),
    (0.82, 'Call 555-0148', .09, INK),
], border=WOOD_DARK)
sign('st_nocredit', (256, 128), (234, 226, 206), [
    (0.35, 'CASH ONLY', .26, RUST),
    (0.70, 'No credit today.', .19, INK),
], border=INK)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def ceiling_z(x):
    """Height of the pitched interior ceiling at local x (stays safely inside des_shingles roof)."""
    return H_EAVE + (H_RIDGE - H_EAVE) * (1.0 - abs(x - RIDGE_X) / (X1 - RIDGE_X))


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall_rect(axis, at, a0, a1, facing, holes=()):
    bands = ((F, 1.05, WAIN_T, 1.2, (226, 224, 212)), (1.05, H_EAVE, PAINT, 1.2, (238, 232, 216)))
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
    # Dado rail at 1.05 m & skirting board along floor
    for z0, z1, col, thick in ((1.03, 1.085, WOOD_DARK, 0.025), (F, F + 0.11, WOOD_DARK, 0.02)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PINE_T, col)


def solid_wall(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H_RIDGE, H_RIDGE)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.08 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Floor + doorway thresholds reaching exact outer building wall planes (zero gap between room floor and pavement)
flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 0.90)
flat(DOOR_F_RAW[0] - 0.01, Y1, DOOR_F_RAW[1] + 0.01, OUT_Y1 + 0.01, F, True, FLOOR_T, 0.90)
flat(DOOR_B_RAW[0] - 0.01, OUT_Y0 - 0.01, DOOR_B_RAW[1] + 0.01, Y0, F, True, FLOOR_T, 0.90)
m.solid((OUT_X0, OUT_Y0, F - 0.14), (OUT_X1, OUT_Y1, F))

# Pitched planked wood ceiling (west slope + east slope)
slope_dx = RIDGE_X - X0
slope_dz = H_RIDGE - H_EAVE
slope_len = math.hypot(slope_dx, slope_dz)
wn = (slope_dz / slope_len, 0, -slope_dx / slope_len)
en = (-slope_dz / slope_len, 0, -slope_dx / slope_len)
m.face([(X0, Y0, H_EAVE), (RIDGE_X, Y0, H_RIDGE), (RIDGE_X, Y1, H_RIDGE), (X0, Y1, H_EAVE)],
       wn, PINE_T, (222, 206, 182), 1.4, light=1.18)
m.face([(RIDGE_X, Y0, H_RIDGE), (X1, Y0, H_EAVE), (X1, Y1, H_EAVE), (RIDGE_X, Y1, H_RIDGE)],
       en, PINE_T, (216, 200, 176), 1.4, light=1.18)
# Ridge beam + 3 timber tie beams with short king-posts (skip only hidden TOP face 'Z' under the gable roof)
m.box((RIDGE_X - 0.07, Y0, H_RIDGE - 0.16), (RIDGE_X + 0.07, Y1, H_RIDGE), PINE_T, WOOD_DARK, skip='Z')
for by in (0.0, 3.0, 6.0):
    m.box((X0, by - 0.06, H_EAVE - 0.06), (X1, by + 0.06, H_EAVE + 0.08), PINE_T, WOOD_DARK, skip='Z')
    m.box((RIDGE_X - 0.055, by - 0.05, H_EAVE + 0.08), (RIDGE_X + 0.055, by + 0.05, H_RIDGE - 0.12), PINE_T, WOOD_DARK, skip='Z')

# Walls (north and south also have triangular gable infills up to H_RIDGE)
north_holes = [(DOOR_F[0], DOOR_F[1], F, DOOR_F[2])] + [(a, b, SILL, HEAD) for a, b in NORTH_WINDOWS]
south_holes = [(DOOR_B[0], DOOR_B[1], F, DOOR_B[2])]
wall_rect(1, Y1, X0, X1, -1, north_holes)
wall_rect(1, Y0, X0, X1, 1, south_holes)
wall_rect(0, X0, Y0, Y1, 1)
wall_rect(0, X1, Y0, Y1, -1)
# Triangular gable infills
m.face([(X0, Y1, H_EAVE), (X1, Y1, H_EAVE), (RIDGE_X, Y1, H_RIDGE)], (0, -1, 0), PAINT, (234, 228, 212), 1.2)
m.face([(X0, Y0, H_EAVE), (RIDGE_X, Y0, H_RIDGE), (X1, Y0, H_EAVE)], (0, 1, 0), PAINT, (234, 228, 212), 1.2)

solid_wall(1, Y1, X0, X1, 1, north_holes)
solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(0, X0, Y0, Y1, -1)
solid_wall(0, X1, Y0, Y1, 1)
m.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)

for a, b in NORTH_WINDOWS:
    mid_x = (a + b) / 2
    # Outer perimeter frame (skip outer faces touching the wall reveal to avoid coplanar z-fighting) + center mullion
    frames.mesh.box((a, NORTH_GLASS - 0.04, SILL), (b, NORTH_GLASS + 0.04, SILL + 0.05), PAINT, SAGE_DARK, skip='xXz')
    frames.mesh.box((a, NORTH_GLASS - 0.04, HEAD - 0.05), (b, NORTH_GLASS + 0.04, HEAD), PAINT, SAGE_DARK, skip='xXZ')
    frames.mesh.box((a, NORTH_GLASS - 0.04, SILL), (a + 0.05, NORTH_GLASS + 0.04, HEAD), PAINT, SAGE_DARK, skip='xzZ')
    frames.mesh.box((b - 0.05, NORTH_GLASS - 0.04, SILL), (b, NORTH_GLASS + 0.04, HEAD), PAINT, SAGE_DARK, skip='XzZ')
    frames.mesh.box((mid_x - 0.022, NORTH_GLASS - 0.028, SILL + 0.05), (mid_x + 0.022, NORTH_GLASS + 0.028, HEAD - 0.05), PAINT, SAGE_DARK)
    # Interior wooden windowsill (starts at Y1 so it never overlaps cut.frame sill in the wall reveal)
    frames.mesh.box((a - 0.05, Y1 - 0.08, SILL - 0.015), (b + 0.05, Y1 + 0.005, SILL + 0.035), PINE_T, (186, 152, 112))
    # Clear glass pane
    glass.mesh.face([(a + 0.04, NORTH_GLASS, SILL + 0.04), (b - 0.04, NORTH_GLASS, SILL + 0.04),
                     (b - 0.04, NORTH_GLASS, HEAD - 0.04), (a + 0.04, NORTH_GLASS, HEAD - 0.04)],
                    (0, -1, 0), 'a51_glass', (214, 222, 226), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((a, NORTH_GLASS - 0.02, SILL), (b, NORTH_GLASS + 0.02, HEAD))

# Painted timber jambs filling the exact gap between raw door cutouts and the 0.89 x 2.07 clear openings
# Recessed 2.5 cm inside the wall reveal (and outer faces skipped) so zero coplanar z-fighting occurs with des_ntshop5_.
frames.mesh.box((DOOR_F_RAW[0] + 0.004, Y1 + 0.025, 0.02), (DOOR_F[0], OUT_Y1 - 0.025, DOOR_F_RAW[2] - 0.006), PAINT, SAGE_DARK, solid=True, skip='xZ')
frames.mesh.box((DOOR_F[1], Y1 + 0.025, 0.02), (DOOR_F_RAW[1] - 0.004, OUT_Y1 - 0.025, DOOR_F_RAW[2] - 0.006), PAINT, SAGE_DARK, solid=True, skip='XZ')
frames.mesh.box((DOOR_F[0], Y1 + 0.025, DOOR_F[2]), (DOOR_F[1], OUT_Y1 - 0.025, DOOR_F_RAW[2] - 0.006), PAINT, SAGE_DARK, solid=True, skip='xXZ')

frames.mesh.box((DOOR_B_RAW[0] + 0.004, OUT_Y0 + 0.025, 0.02), (DOOR_B[0], Y0 - 0.025, DOOR_B_RAW[2] - 0.006), PAINT, SAGE_DARK, solid=True, skip='xZ')
frames.mesh.box((DOOR_B[1], OUT_Y0 + 0.025, 0.02), (DOOR_B_RAW[1] - 0.004, Y0 - 0.025, DOOR_B_RAW[2] - 0.006), PAINT, SAGE_DARK, solid=True, skip='XZ')
frames.mesh.box((DOOR_B[0], OUT_Y0 + 0.025, DOOR_B[2]), (DOOR_B[1], Y0 - 0.025, DOOR_B_RAW[2] - 0.006), PAINT, SAGE_DARK, solid=True, skip='xXZ')

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging doors (open +-90 deg to BOTH sides!)
front_door = p.door('glass', (DOOR_F_C - 0.475, 8.92, F), 0)
back_door = p.door('steel', (DOOR_B_C - 0.475, -2.79, F), 0)

# Exterior sign mounted cleanly IN FRONT of the north grey clapboard parapet (y = 0.008..0.062 -> clear of wall at 9.086)
# Winding of front face points +y (north toward the street), UV left-to-right from the street perspective.
_sw, _sh, _sd0, _sd1 = 3.20, 0.78, 0.008, 0.062
_sv = np.array([
    [-_sw / 2, _sd1, 2.52], [_sw / 2, _sd1, 2.52], [_sw / 2, _sd1, 2.52 + _sh], [-_sw / 2, _sd1, 2.52 + _sh],
    [-_sw / 2, _sd0, 2.52], [_sw / 2, _sd0, 2.52], [_sw / 2, _sd0, 2.52 + _sh], [-_sw / 2, _sd0, 2.52 + _sh],
], float)
_st = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 7, 3], [0, 4, 7], [1, 2, 6], [1, 6, 5], [3, 6, 2], [3, 7, 6], [0, 5, 4], [0, 1, 5]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[1, 1], [0, 1], [0, 0], [1, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[0, 1, 0]] * 4 + [[0, -1, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('st_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PINE_T, (*WOOD_DARK, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (DOOR_F_C, OUT_Y1, 0.0))

# ---------------------------------------------------------------------------------------------------- cut des_ntshop5_
# Cut ONLY inside the grey clapboard unit (x >= 12.8), leaving the west brick building completely untouched!
parts = []
vis_holes = [
    ((DOOR_F_RAW[0], Y1 - 0.01, 0.01), (DOOR_F_RAW[1], OUT_Y1 + 0.04, DOOR_F_RAW[2])),
    ((DOOR_B_RAW[0], OUT_Y0 - 0.04, 0.01), (DOOR_B_RAW[1], Y0 + 0.01, DOOR_B_RAW[2])),
] + [((a, Y1 - 0.01, SILL), (b, OUT_Y1 + 0.04, HEAD)) for a, b in NORTH_WINDOWS]

col_holes = [
    ((DOOR_F_RAW[0], Y1 - 0.01, -0.05), (DOOR_F_RAW[1], OUT_Y1 + 0.08, DOOR_F_RAW[2] + 0.01)),
    ((DOOR_B_RAW[0], OUT_Y0 - 0.08, -0.05), (DOOR_B_RAW[1], Y0 + 0.01, DOOR_B_RAW[2] + 0.01)),
] + [((a, Y1 - 0.01, SILL), (b, OUT_Y1 + 0.08, HEAD)) for a, b in NORTH_WINDOWS]

# Room box keeps outer side walls & roof intact while removing old floor (z=0.047) inside
ROOM = ((X0 - 0.01, Y0 - 0.01, 0.01), (X1 + 0.01, Y1 + 0.01, 2.65))
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Return jamb faces in the building's own grey slats texture so the cut wall thickness is solid from outside
SLAT_UV = 0.25
parts.append(cut.frame((DOOR_F_RAW[0], Y1, 0.0), (DOOR_F_RAW[1], OUT_Y1, DOOR_F_RAW[2]), 1, 'des_greyslats', uv=SLAT_UV))
parts.append(cut.frame((DOOR_B_RAW[0], OUT_Y0, 0.0), (DOOR_B_RAW[1], Y0, DOOR_B_RAW[2]), 1, 'des_greyslats', uv=SLAT_UV))
for a, b in NORTH_WINDOWS:
    parts.append(cut.frame((a, Y1, SILL), (b, OUT_Y1, HEAD), 1, 'des_greyslats', uv=SLAT_UV))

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


def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 16)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.02, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# ---------------------------------------------------------------------------------------------------- plain shop counter
# E-W counter at y = 3.92, x = 18.00..21.20 (3.20 m long, 0.74 m deep), facing north (90) toward front door.
# Clerk stands south of counter at y = 2.95 looking north; customers stand north at y = 4.95 looking south.
CTR_X, CTR_Y = 19.60, 3.92
cs = sets.Set(p, 'shop counter', (CTR_X, CTR_Y, F), 90, 30)
cm = cs.mesh
# Set local: facing=90 means local -y is +y (NORTH, customer front), +y is -y (SOUTH, clerk), +x is +x (EAST), -x is -x (WEST)
cm.box((-1.60, -0.35, 0.0), (1.60, 0.35, 0.89), PINE_T, (186, 152, 112))
cm.box((-1.60, -0.365, 0.0), (1.60, -0.34, 0.10), PAINT, SAGE_DARK)
for ux in (-1.20, -0.40, 0.40, 1.20):
    cm.box((ux - 0.36, -0.36, 0.16), (ux + 0.36, -0.34, 0.80), PINE_T, (162, 128, 92))
cm.box((-1.64, -0.39, 0.89), (1.64, 0.39, 0.94), PAINT, (74, 88, 72))        # worn olive-green laminate top
# Front "CASH ONLY" cardboard card leaning on counter front edge
cm.box((-0.65, -0.33, 0.94), (-0.31, -0.305, 1.11), PAINT, WOOD_DARK,
       faces={'y': dict(texture='st_nocredit', colour=(255, 255, 255), fit=True)})
# Service bell + stack of brown paper bags + small open ledger book + jar of sweets
cm.rod((-0.14, -0.18, 0.94), (-0.14, -0.18, 0.995), 0.05, STEEL, (206, 172, 88), sides=10)
cm.rod((-0.14, -0.18, 0.995), (-0.14, -0.18, 1.01), 0.014, STEEL, (214, 182, 96), sides=8)
for i in range(4):
    cm.box((-1.32 + i * 0.015, -0.16, 0.94 + i * 0.022), (-1.04 + i * 0.015, 0.12, 0.96 + i * 0.022), PAINT, (206, 182, 140))
cm.box((0.92, -0.02, 0.94), (1.28, 0.24, 0.965), PAINT, (228, 222, 206))    # open ledger
cm.rod((0.18, -0.14, 0.94), (0.18, -0.14, 1.14), 0.085, PAINT, (228, 212, 168), sides=10)  # big jar of sweets/eggs
cm.rod((0.18, -0.14, 1.14), (0.18, -0.14, 1.16), 0.09, STEEL, (166, 168, 172), sides=10)
cs.mesh.solid((-1.64, -0.39, 0.0), (1.64, 0.39, 0.94))
cs.occupies((-1.64, -0.39, 0.0), (1.64, 0.39, 1.18))
cs.mesh.make()

# Vintage till (2369 keys at +y in model space -> facing 90 gives yaw 180, putting keys at -y SOUTH toward clerk!)
prop(2369, CTR_X + 0.42, CTR_Y - 0.04, 90, z=F + 0.94, collide=False)
# Desk telephone & coffee mug on counter (east end, beside clerk)
sets.telephone(p, (CTR_X + 1.24, CTR_Y - 0.14, F + 0.94), 270, colour=(62, 58, 52), seed=31)
sets.cup(p, (CTR_X - 0.80, CTR_Y - 0.14, F + 0.94), 90, (226, 218, 198), mug=True, seed=32)

# ---------------------------------------------------------------------------------------------------- shelves (groceries, tools, paint)
# West wall groceries (4 units: y = 1.80..5.80, facing east 0)
sets.shelves(p, (X0, 3.80, F), 0, units=4, levels=4, height=1.88,
             goods=('soup', 'preserves', 'paper', 'cleaning'), frame=STEEL, colour=(118, 126, 114), empty=0.14, seed=41)

# Center low double-sided gondola (3 units: y = 2.50..5.50 at x = 15.65, height 1.46 so you can see across the shop!)
sets.shelves(p, (15.65, 4.00, F), 0, units=3, levels=3, height=1.46, double=True,
             goods=('soup', 'bread', 'sweets', 'preserves'), frame=PINE_T, colour=(174, 146, 108), empty=0.15, seed=42)
# Gondola endcap trim rails aligned to the actual double-sided gondola bounds [15.662..16.490, 2.500..5.500]
gtrim = sets.Set(p, 'gondola trim', (16.076, 4.00, F), 90, 45)
gt = gtrim.mesh
for gy in (-1.515, 1.515):
    gt.box((-0.416, gy - 0.02, 0.0), (-0.366, gy + 0.02, 1.46), PINE_T, WOOD_DARK)
    gt.box((0.366, gy - 0.02, 0.0), (0.416, gy + 0.02, 1.46), PINE_T, WOOD_DARK)
    gt.box((-0.416, gy - 0.02, 1.43), (0.416, gy + 0.02, 1.48), PINE_T, WOOD_DARK)
    gt.box((-0.416, gy - 0.02, 0.0), (0.416, gy + 0.02, 0.09), PAINT, SAGE_DARK)
gt.make()

# East wall south: hardware, tools & paint (3 units: y = -1.70..1.30, facing west 180)
sets.shelves(p, (X1, -0.20, F), 180, units=3, levels=4, height=1.88,
             goods=('tools', 'paint', 'cleaning'), frame=STEEL, colour=(104, 106, 108), empty=0.12, seed=43)

# East wall behind clerk (2 units: y = 1.50..3.50, facing west 180 -> right at clerk's back-right!)
sets.shelves(p, (X1, 2.50, F), 180, units=2, levels=4, height=1.88,
             goods=('sweets', 'soup', 'paper'), frame=PINE_T, colour=(164, 134, 98), empty=0.16, seed=44)

# ---------------------------------------------------------------------------------------------------- old fridge, feed sacks, wooden crates
def wooden_crate(cx, cy, z0, w, d, h, facing=0, seed=0, filled=None):
    """A crisp weathered pine wooden crate (much cleaner than the dark game fruit crates)."""
    s = sets.Set(p, 'crate %d' % seed, (cx, cy, z0), facing, seed)
    cm_ = s.mesh
    t = 0.035
    # Corner posts
    for px in (-w / 2, w / 2 - t):
        for py in (-d / 2, d / 2 - t):
            cm_.box((px, py, 0.0), (px + t, py + t, h), PINE_T, WOOD_DARK)
    # Bottom deck
    cm_.box((-w / 2, -d / 2, 0.0), (w / 2, d / 2, 0.03), PINE_T, (162, 130, 92))
    # Horizontal slatted sides
    for sz in (0.04, h * 0.42, h * 0.78):
        sh = min(0.085, h - sz)
        if sh > 0.02:
            cm_.box((-w / 2, -d / 2, sz), (w / 2, -d / 2 + 0.022, sz + sh), PINE_T, (192, 158, 114))
            cm_.box((-w / 2, d / 2 - 0.022, sz), (w / 2, d / 2, sz + sh), PINE_T, (192, 158, 114))
            cm_.box((-w / 2, -d / 2, sz), (-w / 2 + 0.022, d / 2, sz + sh), PINE_T, (182, 148, 106))
            cm_.box((w / 2 - 0.022, -d / 2, sz), (w / 2, d / 2, sz + sh), PINE_T, (182, 148, 106))
    if filled == 'produce':
        for i, (px, py, col) in enumerate(((-0.16, -0.06, (186, 136, 76)), (0.02, 0.04, (198, 150, 86)), (0.18, -0.04, (176, 126, 68)),
                                           (-0.08, 0.10, (192, 142, 82)), (0.12, 0.10, (168, 118, 62)))):
            if abs(px) < w / 2 - 0.08 and abs(py) < d / 2 - 0.08:
                cm_.rod((px, py, 0.03), (px, py, h * 0.76), 0.065, PAINT, col, sides=8)
    elif filled == 'tins':
        for tx in (-0.16, 0.0, 0.16):
            for ty in (-0.10, 0.08):
                if abs(tx) < w / 2 - 0.08 and abs(ty) < d / 2 - 0.08:
                    cm_.rod((tx, ty, 0.03), (tx, ty, h * 0.72), 0.055, STEEL, (190, 192, 186), sides=8)
    elif filled == 'boxes':
        cm_.box((-w / 2 + 0.04, -d / 2 + 0.04, 0.03), (w / 2 - 0.04, d / 2 - 0.04, h * 0.85), PAINT, (196, 174, 138))
    cm_.solid((-w / 2, -d / 2, 0.0), (w / 2, d / 2, h))
    s.occupies((-w / 2, -d / 2, 0.0), (w / 2, d / 2, h))
    cm_.make()


# ONE old fridge (2147 cj_kitch1_fridge: 0.97 x 0.84 x 1.80 m) against the south wall facing north (90)
prop(2147, 19.65, Y0 + 0.45, 90)

# Wooden pallet stacked with burlap animal feed sacks against the south wall (x = 15.85..17.65, y = -2.66..-1.94)
sacks = sets.Set(p, 'animal feed sacks', (16.75, Y0, F), 90, 51)
sm = sacks.mesh
sm.box((-0.90, -0.72, 0.0), (0.90, -0.02, 0.11), PINE_T, (158, 124, 86))
for row, z in enumerate((0.11, 0.35, 0.59)):
    for sx, tex in ((-0.56, FEED_1), (0.0, FEED_2), (0.56, FEED_1)):
        if row == 2 and sx > 0.3:
            continue
        off = 0.03 if row % 2 else -0.02
        sm.box((sx - 0.27 + off, -0.64, z), (sx + 0.27 + off, -0.10, z + 0.23), tex, (255, 255, 255), fit=True)
sm.solid((-0.90, -0.72, 0.0), (0.90, 0.04, 0.86))
sacks.occupies((-0.90, -0.72, 0.0), (0.90, 0.0, 0.90))
sm.make()

# Front-west corner low feed pallet (x = 13.04..13.78, y = 6.25..7.55, clear of west window at 14.05!)
sacks2 = sets.Set(p, 'front feed stack', (X0, 6.90, F), 0, 52)
s2 = sacks2.mesh
s2.box((-0.65, -0.70, 0.0), (0.65, -0.02, 0.10), PINE_T, (158, 124, 86))
for row, z in enumerate((0.10, 0.33)):
    for sx, tex in ((-0.32, FEED_2), (0.32, FEED_1)):
        s2.box((sx - 0.27, -0.62, z), (sx + 0.27, -0.08, z + 0.22), tex, (255, 255, 255), fit=True)
s2.solid((-0.65, -0.70, 0.0), (0.65, 0.04, 0.58))
sacks2.occupies((-0.65, -0.70, 0.0), (0.65, 0.0, 0.60))
s2.make()

# Warm pine wooden supply crates in sunny east-north corner (clear of east window ending at x=20.44!)
wooden_crate(X1 - 0.40, 6.30, F, 0.72, 0.52, 0.38, facing=180, seed=61, filled='boxes')
wooden_crate(X1 - 0.40, 6.30, F + 0.38, 0.68, 0.48, 0.30, facing=184, seed=62, filled='tins')
wooden_crate(X1 - 0.42, 7.25, F, 0.78, 0.54, 0.32, facing=180, seed=63, filled='produce')

# Low produce crate beside west front window (height 0.34 -> well below 0.664 sill!)
wooden_crate(14.92, 8.22, F, 0.80, 0.46, 0.34, facing=90, seed=64, filled='produce')

# Utility corner left of back door (x = 13.02..13.95, y = -2.68..-1.80, clear of back door swing!)
prop(1778, X0 + 0.40, Y0 + 0.44, 45)
prop(2713, 18.60, Y0 + 0.38, 180, z=F + 0.15)     # metal bucket beside fridge

# Stacked weathered pine crate bay on west-south wall under the desert map (zero clash!)
wooden_crate(X0 + 0.46, 0.25, F, 0.90, 0.62, 0.42, facing=0, seed=65, filled='boxes')
wooden_crate(X0 + 0.44, 0.25, F + 0.42, 0.72, 0.50, 0.34, facing=4, seed=66, filled='tins')

# ---------------------------------------------------------------------------------------------------- signs, calendar, map, mats
hang(X0 + 0.005, 3.80, 2.26, 0, 'st_groceries', 1.56, 0.36, 'groceries')
hang(X1 - 0.005, -0.20, 2.26, 180, 'st_tools', 1.48, 0.36, 'tools')
hang(16.75, Y0 + 0.005, 2.02, 90, 'st_feed', 1.38, 0.34, 'feed')
hang(18.14, Y1 - 0.005, 1.56, 270, 'st_hours', 0.48, 0.48, 'hours')
hang(16.24, Y1 - 0.005, 1.56, 270, 'st_notice', 0.50, 0.50, 'notice', tilt=2)
hang(X1 - 0.005, 5.15, 1.62, 180, CAL_T, 0.56, 0.56, 'calendar')
sets.picture(p, (X1, 5.15, F), 180, image=pictures.state_map((-1400, 1200), (400, 2900), (512, 384)),
             width=0.96, height=0.72, z=1.62, mount=0.03, frame=WOOD_DARK) if False else None
# Put map on west-south wall above the crate stack so nothing overlaps the calendar
sets.picture(p, (X0, 0.25, F), 0, image=pictures.state_map((-1400, 1200), (400, 2900), (512, 384)),
             width=0.96, height=0.72, z=1.68, mount=0.03, frame=WOOD_DARK)

# Ribbed rubber doormats inside both doors
mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 70)
mats.mesh.face([(DOOR_F_C - 0.54, 7.82, F + 0.005), (DOOR_F_C + 0.54, 7.82, F + 0.005),
                (DOOR_F_C + 0.54, 8.64, F + 0.005), (DOOR_F_C - 0.54, 8.64, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(DOOR_B_C - 0.52, -2.58, F + 0.005), (DOOR_B_C + 0.52, -2.58, F + 0.005),
                (DOOR_B_C + 0.52, -1.80, F + 0.005), (DOOR_B_C - 0.52, -1.80, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# Industrial enamel dish lamps mounted flush under the tie beams at z = H_EAVE - 0.06 = 2.60
sets.ceiling_lamps(p, (RIDGE_X, 3.00, F), 270, H_EAVE - 0.06 - F, rows=3, columns=2, spacing=(3.0, 3.0),
                   style='dish', colour=(255, 240, 206), seed=80)

# ---------------------------------------------------------------------------------------------------- people (3 locals + shoppers)
CLERK = (19.55, 2.85)
PAY = (19.55, 5.05)
NODES = [
    (DOOR_F_C, 11.4),     # 1 outside front door on sidewalk
    (DOOR_F_C, 7.45),     # 2 inside front door
    (17.25, 5.85),        # 3 front cross-aisle
    (17.25, 1.55),        # 4 back cross-aisle
    (14.43, 1.55),        # 5 west back aisle
    (DOOR_B_C, -1.60),    # 6 inside back door
    (PAY[0], PAY[1]),     # 7 pay spot at counter
    (14.43, 6.20),        # 8 west front aisle
    (19.55, 0.35),        # 9 back hardware/fridge spot
]
LINKS = '1-2,2-3,3-4,4-5,5-6,3-7,2-8,4-9'
# Exits east down the main sidewalk past the building corner so customers never pop in within sight of the windows
EXITS = [(27.5, 11.4), (29.5, 11.4)]
SPOTS = [(7, 270), (8, 180), (9, 0)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, -0.4), *local(X1, Y1, H_RIDGE + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.StorePayasadas]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.StorePayasadas]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=22,50
Clerk=132, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=7, %.0f
''' % (box, ANGLE % 360, node(17.3, 3.0), *local(*CLERK, F + 1.0), turn(90), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(270))

CROWD = [
    (129, (14.40, 3.65), 180, 'COP_AMBIENT, Copbrowse_loop'),   # desert woman browsing west grocery shelves
    (202, (20.15, -0.35), 0, 'COP_AMBIENT, Copbrowse_loop'),    # desert local checking tools & paint
]
p.ini += '\n[Crowd.StorePayasadas]\nRadius=45\nCenter=%s\n' % node(17.3, 3.0) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(DOOR_F_C, 11.2, 0.4)
p.opening((DOOR_F[0], Y1, F), (DOOR_F[1], OUT_Y1, DOOR_F[2]), axis=1)
p.opening((DOOR_B[0], OUT_Y0, F), (DOOR_B[1], Y0, DOOR_B[2]), axis=1)
for a, b in NORTH_WINDOWS:
    p.opening((a, Y1, SILL), (b, OUT_Y1, HEAD), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (DOOR_F_C, 7.45),
    'back door inside': (DOOR_B_C, -1.55),
    'back yard outside': (DOOR_B_C, -4.10),
    'counter checkout': PAY,
    'behind counter': CLERK,
    'west groceries': (14.43, 3.80),
    'gondola east': (16.95, 4.00),
    'tools and paint': (20.25, -0.20),
    'old fridge': (19.65, -1.05),
    'animal feed': (16.75, -1.05),
    'front east corner': (20.25, 6.60),
    'front west corner': (14.55, 6.80),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_F_C, 7.45, 1.65), (DOOR_B_C, -1.55, 1.65), (17.19, 5.85, 1.65), (17.19, 1.55, 1.65),
    (14.43, 5.60, 1.65), (14.43, 1.55, 1.65), (19.55, 5.05, 1.65), (19.55, 2.85, 1.65),
    (19.65, -0.80, 1.65), (16.75, -0.80, 1.65), (19.80, 6.60, 1.65), (14.50, 6.80, 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((17.2, 22.0, 2.3), (17.2, 9.0, 1.8), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((17.3, 3.0, 20.0), (17.3, 3.03, 0.0), (1280, 800), 48, cut=B.position[2] + 2.55)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((16.95, 8.10, 1.72), (18.20, 1.20, 1.25), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((17.30, -1.30, 1.72), (17.20, 7.60, 1.25), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    back = look((14.4, -12.0, 2.1), (16.0, -2.9, 1.6), (1280, 800), 62)
    back.save(os.path.join(folder, 'back.png'))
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
