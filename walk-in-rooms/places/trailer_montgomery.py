"""Lot 4, Montgomery Trailer Park: a cramped, lived-in 1992 travel trailer home (trailer2_01).

Dwight & Brenda's home — dark walnut wood-grain veneer on walls AND ceiling, worn brown-and-burnt-orange carpet,
seven real see-through windows with short mustard-and-rust curtains, a real glass-and-aluminum swinging door,
built-in front dinette bench with faded orange vinyl cushions and a folding laminate table, cramped galley kitchen
with mini-fridge, sink under the small window, two-burner gas cooker with kettle, wood-veneer wheel-well cabinets,
a partial partition with an open doorway, a cozy rear sleeping nook with across-the-back bed and plaid quilt,
flush-mount ceiling lamps with yellowed flat acrylic covers, and a tabletop radio (K-DST, by hand).

Three locals move through the trailer on daily schedules (life.Home): Dwight (161), Brenda (198), and neighbor Earl (160).

Model trailer2_01 (3168) stands 17 times on the map, so this trailer gets its own model number (101760) via [Map] Swap=.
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
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('TrailerMontgomery', 'trailer2_01', (1305, 185), 101760, shared=True)
ORIG = p.building

# Frame of trailer2_01 (angle -59 deg):
# Outer straight box: x = -1.398 (door side) .. +1.398, y = -4.211 (front/hitch) .. +4.367 (rear), roof z = 3.148.
# Front sloped nose peaks at y = -4.992 (z = 1.352); rear tail peaks at y = +5.008 (z = 1.352).
# Dirt ground under the whole trailer is flat at local z = 0.12. Exterior steps sit at z = 0.195 and 0.389.
GROUND = 0.12
F = 0.42          # 30 cm above ground (0.12), just 3 cm step up from the exterior top step (0.389)
H = 2.86          # 2.44 m interior ceiling height, comfortably under the 3.148 m metal roof
X0, X1 = -1.30, 1.30
Y_FLOOR_F, Y_FLOOR_R = -4.52, 4.68
Y_CEIL_F, Y_CEIL_R = -4.20, 4.32

# Exact sloped end profiles (y, z) matching trailer2_01's outer walls inset ~0.10 m
FRONT_PROF = [(-4.52, F), (-4.88, 1.328), (-4.58, 2.367), (-4.20, H)]
REAR_PROF = [(4.68, F), (4.90, 1.352), (4.69, 2.367), (4.32, H)]

# Door opening on -x side (matches trail_win2 exactly: y = -1.047..-0.156, width 0.891 m)
DOOR_Y0, DOOR_Y1 = -1.047, -0.156
DOOR_C = (DOOR_Y0 + DOOR_Y1) / 2
DOOR_TOP = F + 2.07   # 2.49 m (clear height for the 2.10 m leaf; 2.49..2.602 filled with grey header trim)

# Side window openings (exact bounds from trailer2_01)
LEFT_WINS = [(-4.211, -2.781, 1.352, 2.367), (2.148, 3.578, 1.352, 2.367)]
RIGHT_WINS = [(-4.211, -2.781, 1.352, 2.367), (-1.172, -0.461, 1.352, 1.953), (2.148, 3.578, 1.352, 2.367)]
# Sloped end windows
FRONT_WIN = (-1.078, 1.094, 1.328, 2.367)   # wide double window under front awning
REAR_WIN = (-0.344, 0.344, 1.352, 1.945)    # small bedroom rear window

# ---------------------------------------------------------------------------------------------------- helper functions
def local(*q):
    return p.world(q)[0]


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def interp_y(prof, z):
    for (y0, z0), (y1, z1) in zip(prof, prof[1:]):
        if z0 <= z <= z1 or abs(z - z0) < 1e-6 or abs(z - z1) < 1e-6:
            t = 0.0 if abs(z1 - z0) < 1e-6 else (z - z0) / (z1 - z0)
            return y0 + t * (y1 - y0)
    return prof[0][0] if z < prof[0][1] else prof[-1][0]


# ---------------------------------------------------------------------------------------------------- textures
rng = np.random.RandomState(42)

# 1. Dark walnut wood-grain vertical veneer paneling for ALL interior walls
wall_arr = np.zeros((128, 128, 3), dtype=float)
for x in range(128):
    plank = x // 16
    p_shift = rng.uniform(-9, 9) if x % 16 == 0 else p_shift
    groove = -28 if x % 16 == 0 else (-12 if x % 16 == 1 else 0)
    grain = np.sin(np.linspace(0, 6.28 * 3, 128) + plank * 1.7) * 5 + np.sin(np.linspace(0, 19.0, 128) + x * 0.4) * 3
    wall_arr[:, x, 0] = 98 + p_shift + groove + grain
    wall_arr[:, x, 1] = 62 + p_shift * 0.7 + groove * 0.8 + grain * 0.7
    wall_arr[:, x, 2] = 39 + p_shift * 0.5 + groove * 0.6 + grain * 0.45
wall_arr += rng.normal(0, 2.5, (128, 128, 3))
WALL_T = p.texture('tm_wall', Image.fromarray(np.clip(wall_arr, 0, 255).astype(np.uint8)), plain=True)

# 2. Warmer honey-walnut wood-grain veneer strips for the low trailer ceiling
ceil_arr = np.zeros((128, 128, 3), dtype=float)
for y in range(128):
    plank = y // 32
    if y % 32 == 0:
        c_shift = rng.uniform(-7, 7)
    seam = -24 if y % 32 == 0 else (-8 if y % 32 == 1 else 0)
    grain = np.sin(np.linspace(0, 6.28 * 2, 128) + plank * 2.3) * 5 + np.sin(np.linspace(0, 14.0, 128) + y * 0.3) * 3
    ceil_arr[y, :, 0] = 136 + c_shift + seam + grain
    ceil_arr[y, :, 1] = 96 + c_shift * 0.75 + seam * 0.8 + grain * 0.7
    ceil_arr[y, :, 2] = 64 + c_shift * 0.55 + seam * 0.6 + grain * 0.45
ceil_arr += rng.normal(0, 2.0, (128, 128, 3))
CEIL_T = p.texture('tm_ceil', Image.fromarray(np.clip(ceil_arr, 0, 255).astype(np.uint8)), plain=True)

# 3. Worn brown and burnt-orange speckled woven carpet (NOT dirt!)
carp = np.zeros((128, 128, 3), dtype=float)
carp[:, :] = (104, 62, 36)
speck = rng.rand(128, 128)
carp[speck < 0.28] = (152, 78, 36)    # burnt orange tufts
carp[(speck >= 0.28) & (speck < 0.44)] = (132, 92, 54)   # worn tan flecks
carp[speck > 0.84] = (72, 42, 24)     # deep brown shadow tufts
# subtle woven warp/weft ribs + gentle wear patchiness
yy, xx = np.mgrid[0:128, 0:128]
carp += (np.sin(xx * 1.57) * 5 + np.sin(yy * 1.57) * 4)[:, :, None]
carp += (np.sin(xx * 0.098 + 0.5) * np.cos(yy * 0.098) * 8)[:, :, None]
CARPET_T = p.texture('tm_carpet', Image.fromarray(np.clip(carp, 0, 255).astype(np.uint8)), plain=True)

# 4. Short vintage mustard, rust & cream plaid/striped cotton curtains
curt = Image.new('RGB', (128, 128), (198, 168, 102))
dc = ImageDraw.Draw(curt)
for x in range(0, 128, 16):
    dc.rectangle((x, 0, x + 5, 127), fill=(166, 78, 42))
    dc.rectangle((x + 8, 0, x + 11, 127), fill=(224, 206, 162))
for y in range(0, 128, 24):
    dc.rectangle((0, y, 127, y + 3), fill=(138, 66, 36))
    dc.rectangle((0, y + 12, 127, y + 14), fill=(230, 214, 174))
c_arr = np.asarray(curt, float)
# vertical cloth gather shading
c_arr *= (0.86 + 0.14 * np.sin(np.linspace(0, 6.28 * 6, 128)))[None, :, None]
CURTAIN_T = p.texture('tm_curtain', Image.fromarray(np.clip(c_arr, 0, 255).astype(np.uint8)), plain=True)

# 5. Faded burnt-orange vinyl cushion for built-in bench
vin = np.full((128, 128, 3), (172, 86, 42), dtype=float)
vin += rng.normal(0, 4.5, (128, 128, 3))
vin_img = Image.fromarray(np.clip(vin, 0, 255).astype(np.uint8))
dv = ImageDraw.Draw(vin_img)
for k in (0, 64):
    dv.line((0, k, 127, k), fill=(120, 56, 26), width=2)
    dv.line((k, 0, k, 127), fill=(120, 56, 26), width=2)
for bx, by in ((32, 32), (96, 32), (32, 96), (96, 96)):
    dv.ellipse((bx - 4, by - 4, bx + 4, by + 4), fill=(108, 48, 22))
VINYL_T = p.texture('tm_vinyl', vin_img, plain=True)

# 6. Patchwork / plaid brown, ochre & rust quilt for the rear bed
quilt = Image.new('RGB', (128, 128), (156, 114, 72))
dq = ImageDraw.Draw(quilt)
colors_q = [(146, 68, 42), (186, 142, 76), (104, 72, 48), (196, 174, 134)]
for row in range(4):
    for col_i in range(4):
        c = colors_q[(row * 3 + col_i) % len(colors_q)]
        dq.rectangle((col_i * 32, row * 32, col_i * 32 + 31, row * 32 + 31), fill=c, outline=(86, 56, 36), width=2)
q_arr = np.asarray(quilt, float) + rng.normal(0, 4, (128, 128, 3))
QUILT_T = p.texture('tm_quilt', Image.fromarray(np.clip(q_arr, 0, 255).astype(np.uint8)), plain=True)

# 7. Warm yellowed frosted flat ceiling lamp cover
ly, lx = np.mgrid[-1:1:128j, -1:1:128j]
dist = np.clip(np.sqrt(lx * lx + ly * ly), 0, 1.3)
lamp_arr = np.zeros((128, 128, 3), dtype=float)
lamp_arr[:, :, 0] = 255 - dist * 28
lamp_arr[:, :, 1] = 236 - dist * 48
lamp_arr[:, :, 2] = 166 - dist * 68
lamp_arr += rng.normal(0, 2.0, (128, 128, 3))
LAMP_T = p.texture('tm_lamp', Image.fromarray(np.clip(lamp_arr, 0, 255).astype(np.uint8)), plain=True)

# 8. Cream/harvest-gold speckled formica laminate for folding table & kitchen counter
form = np.full((128, 128, 3), (218, 204, 170), dtype=float)
fs = rng.rand(128, 128)
form[fs < 0.08] = (176, 152, 108)
form[fs > 0.94] = (234, 224, 198)
FORMICA_T = p.texture('tm_formica', Image.fromarray(np.clip(form, 0, 255).astype(np.uint8)), plain=True)

# 9. Warm stained plywood cabinet doors
cab = np.full((128, 128, 3), (124, 82, 48), dtype=float)
cab += (np.sin(np.linspace(0, 24, 128))[None, :] * 5)[:, :, None]
cab_img = Image.fromarray(np.clip(cab + rng.normal(0, 2.5, (128, 128, 3)), 0, 255).astype(np.uint8))
dcb = ImageDraw.Draw(cab_img)
dcb.rectangle((4, 4, 123, 123), outline=(72, 44, 24), width=4)
dcb.rectangle((14, 14, 113, 113), outline=(92, 58, 34), width=2)
CAB_T = p.texture('tm_cab', cab_img, plain=True)

# 10. Plain matte paint / enamel texture (for fridge, appliances, trims)
paint_arr = np.clip(rng.normal(236, 3, (64, 64, 1)).repeat(3, 2), 0, 255).astype(np.uint8)
PAINT_T = p.texture('tm_paint', Image.fromarray(paint_arr), plain=True)

# 11. Striped brown & rust woven doormat
mat = Image.new('RGB', (64, 64), (108, 66, 40))
dm = ImageDraw.Draw(mat)
for i in range(0, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(154, 78, 38) if (i // 8) % 2 == 0 else (70, 44, 28))
MAT_T = p.texture('tm_mat', mat, plain=True)

# 12. 1992 Montgomery wall calendar
cal = Image.new('RGB', (256, 256), (236, 228, 206))
dcl = ImageDraw.Draw(cal)
dcl.rectangle((0, 0, 255, 70), fill=(116, 62, 34))
dcl.text((128, 26), 'MONTGOMERY', font=font(22, 'georgiab'), fill=(242, 228, 192), anchor='mm')
dcl.text((128, 52), 'OCTOBER 1992', font=font(17, 'arialbd'), fill=(236, 196, 110), anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dcl.text((22 + i * 35, 88), ch, font=font(14, 'arialbd'), fill=(148, 56, 36) if i == 0 else (70, 50, 34), anchor='mm')
dcl.line((10, 100, 246, 100), fill=(156, 144, 126), width=2)
day = 1
for r in range(5):
    for c_i in range(7):
        if r == 0 and c_i < 4:  # Oct 1, 1992 was Thursday
            continue
        if day > 31:
            break
        x, y = 22 + c_i * 35, 118 + r * 24
        if day == 1:
            dcl.ellipse((x - 12, y - 10, x + 12, y + 10), outline=(176, 48, 34), width=2)
        dcl.text((x, y), str(day), font=font(14, 'arialbd'), fill=(46, 34, 24), anchor='mm')
        day += 1
dcl.text((128, 238), '1st: Trailer rent due', font=font(13, 'arialbd'), fill=(148, 48, 34), anchor='mm')
dcl.rectangle((2, 2, 253, 253), outline=(78, 48, 28), width=4)
CAL_T = p.texture('tm_cal', cal)

# 13. Small fridge note (bold, legible from doorway)
note = Image.new('RGB', (128, 128), (244, 232, 162))
dn = ImageDraw.Draw(note)
dn.ellipse((55, 5, 73, 21), fill=(182, 44, 30))
dn.text((64, 42), 'DWIGHT', font=font(21, 'arialbd'), fill=(36, 26, 18), anchor='mm')
dn.text((64, 67), 'Stew on stove', font=font(16, 'arialbd'), fill=(42, 32, 22), anchor='mm')
dn.text((64, 88), 'Earl at 4pm', font=font(16, 'arialbd'), fill=(42, 32, 22), anchor='mm')
dn.text((64, 110), 'NEED MILK!', font=font(16, 'arialbd'), fill=(166, 38, 26), anchor='mm')
NOTE_T = p.texture('tm_note', note)

# 14. Muted vintage CRT TV picture (landscape bar / warm broadcast glow)
tv_img = Image.new('RGB', (128, 128), (52, 76, 98))
dtv = ImageDraw.Draw(tv_img)
dtv.rectangle((0, 0, 127, 72), fill=(92, 122, 146))
dtv.rectangle((0, 72, 127, 127), fill=(72, 92, 58))
dtv.ellipse((86, 16, 110, 40), fill=(232, 212, 142))
dtv.rectangle((14, 62, 46, 102), fill=(138, 118, 96))
dtv.rectangle((0, 104, 127, 127), fill=(36, 42, 52))
dtv.line((10, 115, 86, 115), fill=(214, 206, 182), width=3)
tv_arr = np.asarray(tv_img, float) + rng.normal(0, 6, (128, 128, 3))
TV_T = p.texture('tm_tv', Image.fromarray(np.clip(tv_arr, 0, 255).astype(np.uint8)))

# 15. Exterior Lot 4 tin plaque
lot = Image.new('RGB', (128, 64), (72, 84, 94))
dl = ImageDraw.Draw(lot)
dl.rectangle((3, 3, 124, 60), outline=(218, 212, 194), width=3)
dl.text((64, 32), 'LOT 4', font=font(30, 'arialbd'), fill=(232, 224, 202), anchor='mm')
LOT_T = p.texture('tm_ext_num', lot)

# 16. Radio front dial face
rad = Image.new('RGB', (128, 64), (42, 36, 30))
dr = ImageDraw.Draw(rad)
dr.rectangle((8, 12, 74, 32), fill=(224, 202, 142), outline=(146, 124, 86), width=2)
for rx in range(14, 70, 6):
    dr.line((rx, 16, rx, 28), fill=(68, 52, 36), width=1)
dr.line((42, 13, 42, 31), fill=(186, 44, 32), width=2)
dr.ellipse((86, 14, 114, 42), outline=(196, 182, 148), width=2)
dr.line((12, 42, 70, 42), fill=(122, 112, 96), width=2)
dr.line((12, 48, 70, 48), fill=(122, 112, 96), width=2)
RADIO_T = p.texture('tm_radio', rad)

# Palette
WOOD_DARK = (72, 44, 26)
WOOD_TRIM = (92, 58, 34)
ALU = (144, 148, 154)
STEEL = sets.STEEL
FRIDGE_COL = (224, 214, 178)    # vintage harvest-cream enamel
RUST = (154, 70, 38)
MUSTARD = (196, 158, 74)
BRASS = (188, 152, 82)
CREAM = (232, 222, 198)

# ---------------------------------------------------------------------------------------------------- cut trailer2_01 & swap model
# Because trailer2_01 stands 17 times on the map, we copy it to our own model number (101760) and use [Map] Swap=.
orig_part = ORIG.parts[0]
# Drop painted window & door materials (trail_win=0, trail_win3=2, trail_win2=6) — keep exact ribbed siding, wheels, steps, vent, hitch!
keep_tris = np.where(~np.isin(orig_part.mat, [0, 2, 6]))[0]
cut_parts = [orig_part.keep(keep_tris)]

# Also cut any trail_side1 faces crossing the door or side windows.
# Do NOT cut FRONT_WIN from trail_side1: trail_win glass is already dropped, and cutting at y=-5.06 would clip the awning underside!
vis_holes = [
    ((-1.48, DOOR_Y0, F), (-1.22, DOOR_Y1, DOOR_TOP)),
    *[((-1.48, a, z0), (-1.22, b, z1)) for a, b, z0, z1 in LEFT_WINS],
    *[((1.22, a, z0), (1.48, b, z1)) for a, b, z0, z1 in RIGHT_WINS],
    ((REAR_WIN[0], 4.78, REAR_WIN[2]), (REAR_WIN[1], 5.06, REAR_WIN[3])),
]
ROOM_CUT = ((X0 + 0.01, -4.19, F + 0.01), (X1 - 0.01, 4.37, H - 0.01))
new_parts = []
for q in cut_parts:
    for low, high in vis_holes:
        q = cut.part(q, low, high)
    new_parts.append(q)

# Collision cut: hollow out main box + punch door and all 5 side windows (front/rear sloped bays aren't in col box 0)
solid = cut.collision(ORIG.collision, *ROOM_CUT)
col_holes = [
    ((-1.50, DOOR_Y0, 0.34), (-1.18, DOOR_Y1, DOOR_TOP + 0.02)),
    *[((-1.50, a, z0), (-1.18, b, z1)) for a, b, z0, z1 in LEFT_WINS],
    *[((1.18, a, z0), (1.50, b, z1)) for a, b, z0, z1 in RIGHT_WINS],
]
for low, high in col_holes:
    solid = cut.collision(solid, low, high)

new_b = scene.Thing(ORIG.name, ORIG.archive, ORIG.position, ORIG.rows, new_parts, solid, ORIG.number, ORIG.quaternion)
p.model(new_b, name='ar_trailmontg')   # 13 letters, <= 19
new_b.outside = True
p.context[p.context.index(ORIG)] = new_b
p.building = new_b
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (ORIG.number, new_b.number, *ORIG.position))

# ---------------------------------------------------------------------------------------------------- room shell (dark wood veneer walls & ceiling + carpet)
shell = sets.Set(p, 'trailer shell', (0, 0, 0), 270, 0)
m = shell.mesh


def flat_quad(pts, normal, texture, tile_sz=1.0, colour=(255, 255, 255), light=1.0):
    m.face(pts, normal, texture, colour, tile_sz, light=light)


def side_wall(at_x, facing, holes):
    """Full dark wood-grain veneer side wall from floor F to ceiling H, watertight across both sloped ends!"""
    normal = (facing, 0, 0)
    # 1. Straight center section (Y_CEIL_F = -4.20 to Y_CEIL_R = 4.32)
    # Notice LEFT/RIGHT front windows start at -4.211 (just 1.1 cm past -4.20) so we extend the straight span to -4.211
    ya_s, yb_s = -4.211, 4.32
    cuts_y = sorted({ya_s, yb_s, *(v for h in holes for v in h[:2] if ya_s <= v <= yb_s)})
    for u0, u1 in zip(cuts_y, cuts_y[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                m.face([(at_x, u0, z), (at_x, u1, z), (at_x, u1, z1), (at_x, u0, z1)], normal, WALL_T, (242, 230, 214), 0.95)
            z = max(z, g1)

    # 2. Front sloped nose wing (from outer sloped FRONT_PROF back to y = -4.19 so it overlaps cleanly with zero seam!)
    for (py0, pz0), (py1, pz1) in zip(FRONT_PROF, FRONT_PROF[1:]):
        m.face([(at_x, py0 - 0.02, pz0), (at_x, -4.19, pz0), (at_x, -4.19, pz1), (at_x, py1 - 0.02, pz1)], normal, WALL_T, (242, 230, 214), 0.95)

    # 3. Rear sloped tail wing (from y = 4.30 out to outer sloped REAR_PROF + 0.02 overlap!)
    for (py0, pz0), (py1, pz1) in zip(REAR_PROF, REAR_PROF[1:]):
        m.face([(at_x, 4.30, pz0), (at_x, py0 + 0.02, pz0), (at_x, py1 + 0.02, pz1), (at_x, 4.30, pz1)], normal, WALL_T, (242, 230, 214), 0.95)

    # Dark baseboard skirting & ceiling cove trim along straight wall
    # Skip baseboard across the wheel arch cutout (y = 0.30..2.28) so no brown bar crosses the tires from outside!
    for z0, z1, col, tk in ((F, F + 0.09, WOOD_DARK, 0.02), (H - 0.06, H, WOOD_DARK, 0.025)):
        a_lo = Y_FLOOR_F if z0 < 1.0 else Y_CEIL_F
        a_hi = Y_FLOOR_R if z0 < 1.0 else Y_CEIL_R
        sub = sorted({a_lo, a_hi, 0.30, 2.28, *(v for h in holes for v in h[:2] if a_lo < v < a_hi)})
        for u0, u1 in zip(sub, sub[1:]):
            if z0 < 1.0 and u0 >= 0.30 - 1e-4 and u1 <= 2.28 + 1e-4:
                continue
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                xa, xb = sorted((at_x, at_x + tk * facing))
                m.box((xa, u0, z0), (xb, u1, z1), WALL_T, col)


def sloped_end_wall(prof, facing_y, win=None):
    """Dark wood-grain veneer sloped front or rear wall, properly split at window bottom AND top so ZERO gaps remain!"""
    normal = (0, facing_y, 0)
    # Build complete list of z breaks including the exact window sill and head!
    z_pts = sorted({z for _, z in prof} | ({win[2], win[3]} if win else set()))
    z_pts = [z for z in z_pts if prof[0][1] - 1e-4 <= z <= prof[-1][1] + 1e-4]
    for z0, z1 in zip(z_pts, z_pts[1:]):
        if z1 - z0 < 0.005:
            continue
        y0, y1 = interp_y(prof, z0), interp_y(prof, z1)
        zm = (z0 + z1) / 2
        if win and win[2] < zm < win[3]:
            # Side piers left & right of the window opening (overlap side walls by 2 cm to seal corners!)
            m.face([(X0 - 0.02, y0, z0), (win[0], y0, z0), (win[0], y1, z1), (X0 - 0.02, y1, z1)], normal, WALL_T, (242, 230, 214), 0.95)
            m.face([(win[1], y0, z0), (X1 + 0.02, y0, z0), (X1 + 0.02, y1, z1), (win[1], y1, z1)], normal, WALL_T, (242, 230, 214), 0.95)
        else:
            # Solid band across full width (above or below window)
            m.face([(X0 - 0.02, y0, z0), (X1 + 0.02, y0, z0), (X1 + 0.02, y1, z1), (X0 - 0.02, y1, z1)], normal, WALL_T, (242, 230, 214), 0.95)


# Floor (worn brown & orange carpet) + doorway threshold extending to outer wall plane
flat_quad([(X0 - 0.02, Y_FLOOR_F - 0.04, F), (X1 + 0.02, Y_FLOOR_F - 0.04, F), (X1 + 0.02, Y_FLOOR_R + 0.04, F), (X0 - 0.02, Y_FLOOR_R + 0.04, F)], (0, 0, 1), CARPET_T, 1.35)
flat_quad([(-1.41, DOOR_Y0, F), (X0, DOOR_Y0, F), (X0, DOOR_Y1, F), (-1.41, DOOR_Y1, F)], (0, 0, 1), CARPET_T, 1.35)
# Wood-grain veneer ceiling (overlap sloped end walls by 2 cm at both ends)
flat_quad([(X0 - 0.02, Y_CEIL_F - 0.04, H), (X1 + 0.02, Y_CEIL_F - 0.04, H), (X1 + 0.02, Y_CEIL_R + 0.04, H), (X0 - 0.02, Y_CEIL_R + 0.04, H)], (0, 0, -1), CEIL_T, 1.4, light=1.12)

# Ceiling seam trim ribs (classic trailer ceiling wood battens!)
for ry in (-3.0, -1.5, 0.0, 1.5, 3.0):
    m.box((X0, ry - 0.025, H - 0.018), (X1, ry + 0.025, H), WALL_T, WOOD_TRIM)

# Corner trim posts stay neatly inside the sloped nose/tail profiles (never poke outside the trailer metal!)
for (py0, pz0), (py1, pz1) in zip(FRONT_PROF, FRONT_PROF[1:]):
    for sx in (X0 + 0.025, X1 - 0.025):
        ya, yb = max(py0, py1) - 0.06, max(py0, py1) + 0.02
        m.box((sx - 0.02, ya, pz0), (sx + 0.02, yb, pz1), WALL_T, WOOD_DARK)
for (py0, pz0), (py1, pz1) in zip(REAR_PROF, REAR_PROF[1:]):
    for sx in (X0 + 0.025, X1 - 0.025):
        ya, yb = min(py0, py1) - 0.02, min(py0, py1) + 0.06
        m.box((sx - 0.02, ya, pz0), (sx + 0.02, yb, pz1), WALL_T, WOOD_DARK)

# Solid floor slab & sloped end walls (side walls already have collision from cut trailer2_01)
m.solid((X0 - 0.12, Y_FLOOR_F - 0.15, F - 0.12), (X1 + 0.12, Y_FLOOR_R + 0.15, F))
m.solid((X0 - 0.08, Y_FLOOR_F - 0.36, F), (X1 + 0.08, Y_FLOOR_F, H))
m.solid((X0 - 0.08, Y_FLOOR_R, F), (X1 + 0.08, Y_FLOOR_R + 0.24, H))
m.solid((X0 - 0.08, Y_FLOOR_F, H), (X1 + 0.08, Y_FLOOR_R, H + 0.08))

# Walls
left_holes = [(DOOR_Y0, DOOR_Y1, F, DOOR_TOP)] + list(LEFT_WINS)
side_wall(X0, 1, left_holes)
side_wall(X1, -1, RIGHT_WINS)
sloped_end_wall(FRONT_PROF, 1, FRONT_WIN)
sloped_end_wall(REAR_PROF, -1, REAR_WIN)

# Dark charcoal wheel-well backing plates behind the tires so no brown cabinet wood shows inside the wheel arches
# Placed at |x| = 1.245 (2.1 cm clear of outer wheel face 1.266) and only covering the open wheel arch (y = 0.34..2.22, z = 0.344..0.81)
m.face([(-1.245, 0.34, 0.344), (-1.245, 2.22, 0.344), (-1.245, 2.22, 0.81), (-1.245, 0.34, 0.81)],
       (-1, 0, 0), PAINT_T, (26, 26, 30))
m.face([(1.245, 0.34, 0.344), (1.245, 2.22, 0.344), (1.245, 2.22, 0.81), (1.245, 0.34, 0.81)],
       (1, 0, 0), PAINT_T, (26, 26, 30))

# Interior partial partition wall separating galley from rear bedroom (y = 2.02..2.10)
# Open central doorway x = -0.48..+0.48 (0.96 m wide — >= 0.90 m clear walkway!)
PART_Y0, PART_Y1 = 2.02, 2.10
m.box((X0, PART_Y0, F), (-0.48, PART_Y1, H), WALL_T, (242, 230, 214), solid=True)
m.box((0.48, PART_Y0, F), (X1, PART_Y1, H), WALL_T, (242, 230, 214), solid=True)
m.box((-0.48, PART_Y0, F + 2.06), (0.48, PART_Y1, H), WALL_T, (242, 230, 214), solid=True)
# Doorway frame casing on the partition opening
m.box((-0.51, PART_Y0 - 0.015, F), (-0.47, PART_Y1 + 0.015, F + 2.08), WALL_T, WOOD_DARK)
m.box((0.47, PART_Y0 - 0.015, F), (0.51, PART_Y1 + 0.015, F + 2.08), WALL_T, WOOD_DARK)
m.box((-0.51, PART_Y0 - 0.015, F + 2.05), (0.51, PART_Y1 + 0.015, F + 2.10), WALL_T, WOOD_DARK)

# Wood-grain wheel-well boxes covering the protruding tires on both sides (y = 0.38..2.18, z = F..0.80)
# On +x side it hides cleanly inside the continuous galley counter; on -x side inside the sideboard cabinet!
shell.mesh.make()

# ---------------------------------------------------------------------------------------------------- windows, short curtains, door & trim
sets.glass(p)
win_frames = sets.Set(p, 'window frames', (0, 0, 0), 270, 1)
win_glass = sets.Set(p, 'window glass', (0, 0, 0), 270, 2)
curtains = sets.Set(p, 'short curtains', (0, 0, 0), 270, 3)


def side_window(side_x, y0, y1, z0, z1, inner_x, facing_in):
    """Real recessed aluminum window frame, clear glass pane, mullion, wood sill, and short gathered curtains."""
    # Inset 2 cm from outer siding (side_x) to avoid coplanar z-fighting, overlap inner wall by 1 cm to seal cavity!
    out_x = side_x + 0.02 * facing_in
    in_x = inner_x + 0.01 * facing_in
    pane_x = (side_x + inner_x) / 2
    x_lo, x_hi = sorted((out_x, in_x))
    # Aluminum perimeter jambs (fills full wall depth cleanly!)
    win_frames.mesh.box((x_lo, y0, z0), (x_hi, y1, z0 + 0.035), PAINT_T, ALU)
    win_frames.mesh.box((x_lo, y0, z1 - 0.035), (x_hi, y1, z1), PAINT_T, ALU)
    win_frames.mesh.box((x_lo, y0, z0), (x_hi, y0 + 0.035, z1), PAINT_T, ALU)
    win_frames.mesh.box((x_lo, y1 - 0.035, z0), (x_hi, y1, z1), PAINT_T, ALU)
    # Horizontal mid-sash bar (authentic trailer jalousie/slider look!)
    ym = (z0 + z1) / 2
    win_frames.mesh.box((pane_x - 0.018, y0, ym - 0.015), (pane_x + 0.018, y1, ym + 0.015), PAINT_T, ALU)
    # Small wood interior sill lip
    sx0, sx1 = sorted((inner_x, inner_x + 0.04 * facing_in))
    win_frames.mesh.box((sx0, y0 - 0.03, z0 - 0.03), (sx1, y1 + 0.03, z0 + 0.01), WALL_T, WOOD_TRIM)
    # Clear glass pane + thin solid box
    q = [(pane_x, y0 + 0.02, z0 + 0.02), (pane_x, y1 - 0.02, z0 + 0.02),
         (pane_x, y1 - 0.02, z1 - 0.02), (pane_x, y0 + 0.02, z1 - 0.02)]
    win_glass.mesh.face(q, (facing_in, 0, 0), 'a51_glass', (215, 224, 228), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    win_glass.mesh.solid((pane_x - 0.015, y0, z0), (pane_x + 0.015, y1, z1))

    # Short gathered vintage curtains (rod, valance across top, two tied-back side panels hanging just past sill!)
    cx0, cx1 = sorted((inner_x + 0.018 * facing_in, inner_x + 0.068 * facing_in))
    rod_x = inner_x + 0.045 * facing_in
    curtains.mesh.rod((rod_x, y0 - 0.09, z1 + 0.05), (rod_x, y1 + 0.09, z1 + 0.05), 0.011, STEEL, BRASS, sides=6)
    # Short top valance
    curtains.mesh.box((cx0, y0 - 0.07, z1 - 0.14), (cx1, y1 + 0.07, z1 + 0.06), CURTAIN_T, (255, 246, 224))
    # Two short side curtain panels (stop just 4 cm below sill, clearly leaving most of window open!)
    pw = min(0.24, (y1 - y0) * 0.24)
    curtains.mesh.box((cx0, y0 - 0.06, z0 - 0.04), (cx1, y0 + pw, z1 - 0.12), CURTAIN_T, (255, 246, 224))
    curtains.mesh.box((cx0, y1 - pw, z0 - 0.04), (cx1, y1 + 0.06, z1 - 0.12), CURTAIN_T, (255, 246, 224))


def end_window(prof, outer_y, x0, x1, z0, z1, facing_in):
    """Real sloped front or rear aluminum window + clear glass + short curtains hanging straight inside."""
    y_bot = interp_y(prof, z0)
    y_top = interp_y(prof, z1)
    y_in = y_top if facing_in > 0 else y_top
    ylo, yhi = sorted((outer_y, y_bot))
    # Jambs spanning depth around sloped window
    win_frames.mesh.box((x0, ylo - 0.02, z0), (x1, yhi + 0.02, z0 + 0.035), PAINT_T, ALU)
    yt_lo, yt_hi = sorted((outer_y, y_top))
    win_frames.mesh.box((x0, yt_lo - 0.02, z1 - 0.035), (x1, yt_hi + 0.02, z1), PAINT_T, ALU)
    for sx in (x0, x1 - 0.035):
        win_frames.mesh.face([(sx, outer_y, z0), (sx, y_bot, z0), (sx, y_top, z1), (sx, outer_y, z1)], (-1, 0, 0), PAINT_T, ALU)
        win_frames.mesh.face([(sx + 0.035, outer_y, z0), (sx + 0.035, y_bot, z0), (sx + 0.035, y_top, z1), (sx + 0.035, outer_y, z1)], (1, 0, 0), PAINT_T, ALU)
    if x1 - x0 > 1.2:
        # Center mullion for the wide front double window
        xm = (x0 + x1) / 2
        win_frames.mesh.box((xm - 0.02, (y_bot + outer_y) / 2 - 0.015, z0), (xm + 0.02, (y_top + outer_y) / 2 + 0.015, z1), PAINT_T, ALU)
    # Sloped glass pane + collision
    py_bot = (y_bot + outer_y) / 2
    py_top = (y_top + outer_y) / 2
    q = [(x0 + 0.02, py_bot, z0 + 0.02), (x1 - 0.02, py_bot, z0 + 0.02),
         (x1 - 0.02, py_top, z1 - 0.02), (x0 + 0.02, py_top, z1 - 0.02)]
    win_glass.mesh.face(q, (0, facing_in, 0), 'a51_glass', (215, 224, 228), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    win_glass.mesh.solid((x0, min(py_bot, py_top) - 0.02, z0), (x1, max(py_bot, py_top) + 0.02, z1))

    # Short curtains hung vertically just inside top edge of sloped window
    rod_y = y_top + 0.045 * facing_in
    cy0, cy1 = sorted((y_top + 0.015 * facing_in, y_top + 0.068 * facing_in))
    curtains.mesh.rod((x0 - 0.09, rod_y, z1 + 0.04), (x1 + 0.09, rod_y, z1 + 0.04), 0.011, STEEL, BRASS, sides=6)
    curtains.mesh.box((x0 - 0.07, cy0, z1 - 0.14), (x1 + 0.07, cy1, z1 + 0.05), CURTAIN_T, (255, 246, 224))
    pw = min(0.28, (x1 - x0) * 0.22)
    curtains.mesh.box((x0 - 0.06, cy0, z0 - 0.03), (x0 + pw, cy1, z1 - 0.12), CURTAIN_T, (255, 246, 224))
    curtains.mesh.box((x1 - pw, cy0, z0 - 0.03), (x1 + 0.06, cy1, z1 - 0.12), CURTAIN_T, (255, 246, 224))


for a, b, z0, z1 in LEFT_WINS:
    side_window(-1.398, a, b, z0, z1, X0, 1)
for a, b, z0, z1 in RIGHT_WINS:
    side_window(1.398, a, b, z0, z1, X1, -1)
# Match trailer2_01's exact outer sloped window depth (-4.992 bottom / -4.688 top for front; +4.98 rear) so zero slits remain
end_window(FRONT_PROF, -4.992, *FRONT_WIN, 1)
end_window(REAR_PROF, 4.98, *REAR_WIN, -1)

# Doorway grey aluminum header, rain-gutter drip cap, jambs & threshold trim (seals all slits cleanly!)
win_frames.mesh.box((-1.384, DOOR_Y0, DOOR_TOP), (X0 + 0.01, DOOR_Y1, 2.63), PAINT_T, ALU, solid=True)
win_frames.mesh.box((-1.425, DOOR_Y0 - 0.02, 2.575), (-1.384, DOOR_Y1 + 0.02, 2.63), PAINT_T, ALU)   # trailer rain drip cap
win_frames.mesh.box((-1.384, DOOR_Y0, 0.36), (X0 + 0.01, DOOR_Y1, F), PAINT_T, ALU, solid=True)
win_frames.mesh.box((-1.384, DOOR_Y0, F), (X0 + 0.01, DOOR_Y0 + 0.025, DOOR_TOP), PAINT_T, ALU)
win_frames.mesh.box((-1.384, DOOR_Y1 - 0.025, F), (X0 + 0.01, DOOR_Y1, DOOR_TOP), PAINT_T, ALU)

# Tiny exterior "LOT 4" plaque mounted beside the door (clear of outer siding to prevent z-fighting)
win_frames.mesh.box((-1.426, DOOR_Y0 - 0.32, 1.56), (-1.408, DOOR_Y0 - 0.08, 1.68), PAINT_T, ALU,
                    faces={'x': dict(texture=LOT_T, colour=(255, 255, 255), fit=True)})

win_frames.mesh.make()
win_glass.mesh.make(glass=True)
curtains.mesh.make()

# Swinging real aluminum-and-glass trailer door (hinge on -y side, leaf points +y toward DOOR_Y1)
# Opening is 0.891 m; leaf is 0.95 m -> 3 cm hidden inside jambs on both sides.
front_door = p.door('shop_narrow', (-1.34, DOOR_C - 0.475, F), 90)

# ---------------------------------------------------------------------------------------------------- furniture & cramped lived-in clutter
# 1. BUILT-IN FRONT DINETTE BENCH (faded burnt-orange vinyl cushions + dark wood base + under-bench storage doors)
bench = sets.Set(p, 'built-in bench', (0, 0, 0), 90, 10)
bm = bench.mesh
# Front wall bench spanning full width (facing=90 rotates local (-x, -y) -> building (+x, +y))
bm.box((-1.26, 3.90, F), (1.26, 4.50, F + 0.34), CAB_T, (226, 206, 182))             # wood base box
bm.box((-1.26, 3.86, F), (1.26, 3.90, F + 0.06), WALL_T, WOOD_DARK)                 # kickstrip
bm.box((-1.25, 3.86, F + 0.34), (1.25, 4.52, F + 0.45), VINYL_T, (255, 240, 224))   # orange vinyl seat cushion
# Backrest clearly inside the front wall along the rear edge of the cushion (top z = 1.28, BELOW sill 1.328!)
bm.box((-1.25, 4.30, F + 0.45), (1.25, 4.56, 1.28), VINYL_T, (245, 226, 206))
bm.solid((-1.26, 3.86, F), (1.26, 4.52, F + 0.45))
bm.solid((-1.26, 4.30, F + 0.45), (1.26, 4.56, 1.28))
bench.occupies((-1.26, 3.86, F), (1.26, 4.56, 1.28))
bm.make()

# 2. FOLDING TABLE pulled right in front of the built-in bench (x = 0.14..1.16, y = -3.84..-3.24; real 60 cm narrow trailer table!)
ft = sets.Set(p, 'folding table', (0.65, -3.54, F), 270, 11)
tm = ft.mesh
tm.box((-0.51, -0.30, 0.70), (0.51, 0.30, 0.735), FORMICA_T, (248, 240, 218))   # speckled laminate top
tm.box((-0.52, -0.31, 0.695), (0.52, 0.31, 0.738), STEEL, ALU, skip='z')        # classic ribbed aluminum edging
# Slim brushed-steel folding X/scissor legs with black rubber feet
for lx in (-0.39, 0.39):
    tm.rod((lx, -0.23, 0.0), (lx, 0.21, 0.695), 0.015, STEEL, (166, 170, 176), sides=6)
    tm.rod((lx, 0.23, 0.0), (lx, -0.21, 0.695), 0.015, STEEL, (166, 170, 176), sides=6)
    tm.rod((lx, -0.23, 0.0), (lx, -0.23, 0.03), 0.022, PAINT_T, (38, 38, 42), sides=6)
    tm.rod((lx, 0.23, 0.0), (lx, 0.23, 0.03), 0.022, PAINT_T, (38, 38, 42), sides=6)
tm.rod((-0.39, 0.0, 0.35), (0.39, 0.0, 0.35), 0.013, STEEL, (148, 152, 158), sides=6)  # cross brace
# Lived-in table clutter: ceramic plate, salt/pepper shakers, ketchup bottle, folded newspaper/envelope
tm.rod((-0.18, -0.05, 0.735), (-0.18, -0.05, 0.752), 0.115, PAINT_T, (236, 230, 214), sides=10)
tm.rod((-0.18, -0.05, 0.752), (-0.18, -0.05, 0.764), 0.075, PAINT_T, (156, 76, 46), sides=8)  # soup/stew
tm.rod((0.16, 0.10, 0.735), (0.16, 0.10, 0.805), 0.022, PAINT_T, (234, 228, 214), sides=6)   # salt
tm.rod((0.23, 0.10, 0.735), (0.23, 0.10, 0.805), 0.022, PAINT_T, (108, 92, 76), sides=6)     # pepper
tm.rod((0.30, -0.07, 0.735), (0.30, -0.07, 0.89), 0.028, PAINT_T, (176, 48, 34), sides=8)    # ketchup
tm.box((0.02, -0.18, 0.735), (0.24, -0.03, 0.748), PAINT_T, (226, 218, 196))                  # folded paper
tm.solid((-0.51, -0.30, 0.0), (0.51, 0.30, 0.74))
ft.occupies((-0.51, -0.30, 0.0), (0.51, 0.30, 0.82))
tm.make()
sets.cup(p, (0.52, -3.64, F + 0.735), 20, (232, 220, 192), mug=True, seed=12)
sets.cup(p, (0.80, -3.34, F + 0.735), 160, (172, 92, 52), mug=True, seed=13)

# Folding chair facing the folding table (-y = front of model 1810, so facing=270 puts front at -y!)
chair_s = sets.Set(p, 'folding chair', (0.65, -2.28, F), 270, 14)
chair = chair_s.game(1810, 0, 0, 0)
chair_s.solid_game(chair, 0, 0)
chair_s.mesh.make()

# 3. CRAMPED TV STAND & 1992 CRT TELEVISION on blank -x wall between front window (-2.78) and door (-1.05)
# facing=0 puts front (-y in local? wait: facing=0 rotates by -270=+90 deg so local -y faces +x into the room!)
tvs = sets.Set(p, 'tv stand', (-1.05, -2.05, F), 0, 15)
tvm = tvs.mesh
tvm.box((-0.44, -0.23, 0.0), (0.44, 0.23, 0.60), CAB_T, (206, 186, 162))
tvm.box((-0.40, -0.24, 0.28), (0.40, 0.23, 0.32), WALL_T, WOOD_DARK)
# VHS tape stack on lower shelf
for i, col_v in enumerate(((42, 44, 52), (126, 48, 42), (48, 72, 108), (156, 128, 62))):
    tvm.box((-0.28, -0.14, 0.32 + i * 0.032), (-0.06, 0.04, 0.35 + i * 0.032), PAINT_T, col_v)
# Boxy 1992 wood-grain portable CRT TV facing +x into the room!
tvm.box((-0.28, -0.19, 0.60), (0.28, 0.19, 1.00), WALL_T, (158, 122, 86))
tvm.box((-0.26, -0.205, 0.63), (0.12, -0.185, 0.96), PAINT_T, (36, 38, 42),
        faces={'y': dict(texture=TV_T, colour=(255, 255, 255), fit=True)})
tvm.box((0.15, -0.20, 0.64), (0.25, -0.185, 0.94), PAINT_T, (52, 48, 44))   # control panel bezel
for ky in (0.74, 0.84):
    tvm.rod((0.20, -0.215, ky), (0.20, -0.195, ky), 0.02, STEEL, (192, 188, 178), sides=8)  # dial knobs
# Rabbit-ear V antenna on top of the CRT
tvm.rod((0.0, 0.0, 1.00), (0.0, 0.0, 1.04), 0.035, PAINT_T, (42, 42, 46), sides=6)
tvm.rod((0.0, 0.0, 1.04), (-0.22, 0.04, 1.38), 0.008, STEEL, (200, 204, 210), sides=5)
tvm.rod((0.0, 0.0, 1.04), (0.22, 0.04, 1.38), 0.008, STEEL, (200, 204, 210), sides=5)
tvm.solid((-0.44, -0.23, 0.0), (0.44, 0.23, 1.00))
tvs.occupies((-0.44, -0.23, 0.0), (0.44, 0.23, 1.38))
tvm.make()

# 4. GALLEY KITCHEN along +x wall (y = -2.22 to +2.02, hiding the +x wheel well cleanly at y = 0.44..2.12!)
kit = sets.Set(p, 'galley kitchen', (0, 0, 0), 270, 20)
km = kit.mesh
# Small vintage cream mini-fridge-freezer (y = -1.96..-1.40, 23 cm clear of middle window at -1.17..-0.46!)
km.box((0.68, -1.96, F), (1.30, -1.40, F + 1.48), PAINT_T, FRIDGE_COL)
km.box((0.65, -1.94, F + 0.06), (0.685, -1.42, F + 1.02), PAINT_T, (232, 222, 186))    # lower door
km.box((0.65, -1.94, F + 1.05), (0.685, -1.42, F + 1.45), PAINT_T, (232, 222, 186))    # freezer door
km.box((0.625, -1.89, F + 0.62), (0.65, -1.86, F + 0.92), STEEL, (192, 196, 200))      # fridge handle
km.box((0.625, -1.89, F + 1.12), (0.65, -1.86, F + 1.32), STEEL, (192, 196, 200))      # freezer handle
# Tiny note stuck to the fridge door!
km.box((0.642, -1.78, F + 1.14), (0.652, -1.56, F + 1.36), PAINT_T, FRIDGE_COL,
       faces={'x': dict(texture=NOTE_T, colour=(255, 255, 255), fit=True)})

# Continuous galley base cabinets (y = -1.40..+2.02, height 0.84 -> top z = 1.26, safely BELOW 1.352 window sill!)
km.box((0.68, -1.40, F), (1.30, 2.02, F + 0.82), WALL_T, (214, 192, 168))
km.box((0.68, -1.40, F), (0.71, 2.02, F + 0.08), WALL_T, WOOD_DARK)                    # kickplate
for dy in (-1.20, -0.76, 0.82, 1.36, 1.80):
    km.box((0.665, dy - 0.19, F + 0.14), (0.685, dy + 0.19, F + 0.76), CAB_T, (230, 210, 184))
    km.box((0.645, dy + 0.12, F + 0.56), (0.665, dy + 0.14, F + 0.66), STEEL, BRASS)   # brass pull
# Countertop laminate + backsplash lip (stops below window!)
km.box((0.65, -1.40, F + 0.82), (1.30, 2.02, F + 0.86), FORMICA_T, (246, 236, 212))
km.box((1.24, -1.40, F + 0.86), (1.30, 2.02, F + 0.92), FORMICA_T, (240, 230, 206))

# Stainless sink directly under small middle window (y = -1.17..-0.46)
km.box((0.78, -1.12, F + 0.855), (1.18, -0.52, F + 0.872), STEEL, (112, 118, 126))
km.rod((0.98, -0.82, F + 0.872), (0.98, -0.82, F + 0.878), 0.036, STEEL, (42, 44, 48), sides=8)
km.box((0.84, -0.44, F + 0.86), (0.90, -0.38, F + 0.99), PAINT_T, (74, 134, 92))       # dish soap bottle
km.box((0.84, -1.32, F + 0.86), (0.94, -1.22, F + 0.895), PAINT_T, (226, 194, 68))     # yellow sponge

# Two-burner trailer gas cooker/oven (y = -0.18..+0.44) with grates, oven door, knobs & whistling kettle
km.box((0.66, -0.16, F + 0.12), (0.685, 0.42, F + 0.64), PAINT_T, (64, 58, 52))        # oven door
km.box((0.635, -0.12, F + 0.56), (0.66, 0.38, F + 0.59), STEEL, (186, 190, 196))       # oven handle
km.box((0.665, -0.16, F + 0.68), (0.685, 0.42, F + 0.80), PAINT_T, (182, 178, 166))    # knob strip
for ky in (-0.08, 0.04, 0.18, 0.32):
    km.rod((0.648, ky, F + 0.74), (0.668, ky, F + 0.74), 0.022, PAINT_T, (38, 36, 36), sides=8)
km.box((0.72, -0.16, F + 0.86), (1.24, 0.42, F + 0.878), STEEL, (72, 74, 78))          # black enamel stovetop
for by in (-0.01, 0.27):
    for bx in (0.86, 1.08):
        km.rod((bx, by, F + 0.878), (bx, by, F + 0.892), 0.068, STEEL, (42, 42, 46), sides=10)
# Old cast-iron/steel stew pot with handles & simmering lid + red enamel kettle with spout & handle
km.vessel((0.86, -0.01, F + 0.892), 0.13, 0.105, 0.012, 0.10, (78, 82, 88), (154, 78, 42))
km.box((0.86 - 0.135, -0.025, F + 0.98), (0.86 - 0.105, 0.005, F + 1.00), STEEL, (42, 42, 46))
km.box((0.86 + 0.105, -0.025, F + 0.98), (0.86 + 0.135, 0.005, F + 1.00), STEEL, (42, 42, 46))
km.rod((1.08, 0.27, F + 0.892), (1.08, 0.27, F + 0.99), 0.072, STEEL, (182, 62, 38), sides=10, end_radius=0.052)  # red enamel kettle body
km.rod((1.08, 0.27, F + 0.99), (1.08, 0.27, F + 1.02), 0.036, STEEL, (42, 42, 46), sides=8)                     # lid cap
km.rod((1.08, 0.27, F + 1.02), (1.08, 0.27, F + 1.085), 0.012, STEEL, (42, 42, 46), sides=6)                    # handle post
km.rod((1.08, 0.20, F + 1.075), (1.08, 0.34, F + 1.075), 0.012, STEEL, (42, 42, 46), sides=6)                   # handle grip
km.rod((1.01, 0.27, F + 0.93), (0.97, 0.27, F + 1.02), 0.013, STEEL, (182, 62, 38), sides=6)                    # kettle spout

# Countertop items over the wheel-well counter (y = 0.55..2.00): tabletop radio, cereal box, coffee tin, breadbox, mug
km.box((0.82, 0.96, F + 0.86), (1.10, 1.38, F + 1.08), WALL_T, (118, 76, 46),
       faces={'x': dict(texture=RADIO_T, colour=(255, 255, 255), fit=True)})           # 1992 tabletop radio!
km.rod((1.02, 1.28, F + 1.08), (1.06, 1.48, F + 1.38), 0.006, STEEL, (196, 200, 206), sides=5)  # radio whip antenna
km.box((0.88, 1.56, F + 0.86), (1.16, 1.88, F + 1.04), PAINT_T, (218, 198, 152))       # breadbox
km.rod((0.92, 0.72, F + 0.86), (0.92, 0.72, F + 1.02), 0.062, PAINT_T, (148, 62, 40), sides=10)  # coffee tin
km.box((1.04, 1.42, F + 0.86), (1.22, 1.52, F + 1.12), PAINT_T, (214, 168, 72))        # cereal box

# Overhead dark-wood trailer wall cabinets along +x (y = -0.30..+2.00, clear of BOTH middle and rear windows!)
km.box((0.96, -0.30, 1.92), (1.30, 2.00, 2.56), WALL_T, (220, 196, 170))
for dy in (-0.02, 0.56, 1.14, 1.72):
    km.box((0.94, dy - 0.25, 1.96), (0.96, dy + 0.25, 2.52), CAB_T, (232, 212, 186))
    km.box((0.922, dy + 0.16, 2.06), (0.94, dy + 0.18, 2.15), STEEL, BRASS)

km.solid((0.66, -1.96, F), (1.30, -1.40, F + 1.48))
km.solid((0.65, -1.40, F), (1.30, 2.02, F + 0.86))
kit.occupies((0.65, -1.96, F), (1.30, 2.02, 2.56))
km.make()
sets.tap(p, (1.14, -0.82, F + 0.86), 180, seed=21)

# 5. LEFT WHEEL-WELL SIDEBOARD & COAT HOOKS (x = -1.30..-0.86, y = 0.40..2.02 — hides -x wheel well cleanly!)
sb = sets.Set(p, 'sideboard', (0, 0, 0), 270, 22)
sbm = sb.mesh
# Sideboard sits at x = -1.24..-0.86, clear of the exterior wheel (-1.266) so zero coplanar faces!
sbm.box((-1.24, 0.40, F), (-0.86, 2.02, F + 0.82), CAB_T, (218, 196, 172))
sbm.box((-1.24, 0.40, F + 0.82), (-0.84, 2.02, F + 0.86), WALL_T, WOOD_TRIM)
# Stacked magazines, metal toolbox, flashlight, small brass lamp
sbm.box((-1.18, 0.56, F + 0.86), (-0.94, 0.84, F + 0.91), PAINT_T, (186, 152, 82))
sbm.box((-1.16, 0.60, F + 0.91), (-0.96, 0.82, F + 0.94), PAINT_T, (148, 66, 48))
sbm.box((-1.22, 1.02, F + 0.86), (-0.98, 1.44, F + 1.04), STEEL, (162, 54, 42))        # red metal toolbox
sbm.box((-1.12, 1.12, F + 1.04), (-1.08, 1.34, F + 1.09), STEEL, (192, 196, 200))      # handle
sbm.rod((-1.08, 1.72, F + 0.86), (-1.08, 1.72, F + 1.04), 0.06, STEEL, BRASS, sides=10)
sbm.rod((-1.08, 1.72, F + 1.04), (-1.08, 1.72, F + 1.24), 0.13, CURTAIN_T, (242, 220, 168), sides=10, end_radius=0.075)
# Wooden wall coat rack with 2 pegs & a hanging flannel jacket
sbm.box((-1.30, 0.68, 1.78), (-1.26, 1.44, 1.88), WALL_T, WOOD_DARK)
for py in (0.82, 1.04, 1.28):
    sbm.rod((-1.26, py, 1.83), (-1.18, py, 1.85), 0.015, WALL_T, WOOD_TRIM, sides=6)
sbm.box((-1.24, 0.94, 1.18), (-1.12, 1.14, 1.82), CURTAIN_T, (156, 78, 52))            # hanging jacket
sbm.solid((-1.30, 0.40, F), (-0.84, 2.02, F + 0.86))
sb.occupies((-1.30, 0.40, F), (-0.84, 2.02, 1.88))
sbm.make()

# 6. REAR BEDROOM NOOK (y = 2.10..4.68): across-the-back trailer bed + chest of drawers + hamper + boots
bed = sets.Set(p, 'rear bed', (0, 0, 0), 270, 30)
bdm = bed.mesh
# Across-the-back bed (x = -0.84..+1.28, y = 3.38..4.68; 2.12 x 1.30 m!) — mattress top z = 0.98, BELOW rear window sill 1.352!
bdm.box((-0.84, 3.38, F), (1.28, 4.68, F + 0.30), WALL_T, WOOD_DARK)                   # wooden platform base
bdm.box((-0.82, 3.40, F + 0.30), (1.26, 4.66, F + 0.54), PAINT_T, (226, 218, 198))     # mattress edge
bdm.box((-0.85, 3.37, F + 0.36), (0.86, 4.69, F + 0.56), QUILT_T, (250, 240, 224))     # plaid quilt draped slightly past edges
# Two softer layered pillows tucked at the +x head end of the bed (warm cream & rust-striped cases)
for py0, py1, pcol in ((3.48, 3.98, (238, 226, 200)), (4.06, 4.56, (226, 210, 184))):
    bdm.box((0.84, py0, F + 0.54), (1.24, py1, F + 0.65), PAINT_T, pcol)
    bdm.box((0.88, py0 + 0.04, F + 0.65), (1.20, py1 - 0.04, F + 0.70), PAINT_T, tuple(c - 8 for c in pcol))
# Small corner nightstand tucked at the -x foot/side gap (x = -1.28..-0.86, y = 3.92..4.66)
bdm.box((-1.28, 3.92, F), (-0.86, 4.66, F + 0.60), CAB_T, (218, 196, 172))
bdm.rod((-1.06, 4.30, F + 0.60), (-1.06, 4.30, F + 0.72), 0.045, STEEL, BRASS, sides=8)
bdm.box((-1.14, 4.02, F + 0.60), (-0.98, 4.14, F + 0.69), PAINT_T, (46, 50, 56))       # alarm clock
bdm.solid((-1.28, 3.38, F), (1.28, 4.68, F + 0.60))
bed.occupies((-1.28, 3.38, F), (1.28, 4.68, F + 0.80))
bdm.make()

# Low chest of drawers under rear-left window (x = -1.28..-0.82, y = 2.24..3.16, top z = F+0.78 = 1.20 < 1.352 sill!)
chest = sets.Set(p, 'bedroom chest', (0, 0, 0), 270, 31)
chm = chest.mesh
chm.box((-1.28, 2.24, F), (-0.82, 3.16, F + 0.78), WALL_T, (216, 194, 170))
for dz in (0.14, 0.36, 0.58):
    chm.box((-0.82, 2.30, F + dz), (-0.80, 3.10, F + dz + 0.16), CAB_T, (232, 212, 186))
    chm.rod((-0.78, 2.70, F + dz + 0.08), (-0.80, 2.70, F + dz + 0.08), 0.018, STEEL, BRASS, sides=6)
chm.box((-1.18, 2.36, F + 0.78), (-1.00, 2.50, F + 0.86), PAINT_T, (238, 232, 222))    # tissue box
chm.box((-1.18, 2.86, F + 0.78), (-1.12, 3.04, F + 1.00), WALL_T, WOOD_DARK)           # small framed photo
chm.solid((-1.28, 2.24, F), (-0.82, 3.16, F + 0.78))
chest.occupies((-1.28, 2.24, F), (-0.82, 3.16, F + 1.02))
chm.make()

# Laundry hamper & work boots under rear-right window (x = 0.78..1.28, y = 2.32..3.12, top < 1.352!)
hamp = sets.Set(p, 'hamper', (0, 0, 0), 270, 32)
hm = hamp.mesh
hm.box((0.86, 2.34, F), (1.26, 2.76, F + 0.58), CURTAIN_T, (188, 168, 134))
hm.box((0.85, 2.33, F + 0.58), (1.27, 2.77, F + 0.62), WALL_T, WOOD_TRIM)
# Pair of muddy work boots beside the hamper
for by in (2.88, 3.04):
    hm.box((0.92, by, F), (1.18, by + 0.10, F + 0.08), PAINT_T, (84, 56, 36))
    hm.box((1.06, by, F + 0.08), (1.18, by + 0.10, F + 0.24), PAINT_T, (84, 56, 36))
hm.solid((0.86, 2.34, F), (1.26, 2.76, F + 0.62))
hamp.occupies((0.86, 2.34, F), (1.26, 3.16, F + 0.64))
hm.make()

# ---------------------------------------------------------------------------------------------------- doormat, calendar, map & flat yellowed ceiling lamps
decor = sets.Set(p, 'trailer decor', (0, 0, 0), 270, 40)
dm2 = decor.mesh
# Small woven doormat right inside the entry door
dm2.face([(-1.26, DOOR_C - 0.36, F + 0.005), (-0.72, DOOR_C - 0.36, F + 0.005),
          (-0.72, DOOR_C + 0.36, F + 0.005), (-1.26, DOOR_C + 0.36, F + 0.005)],
         (0, 0, 1), MAT_T, fit=True)
# 1992 Montgomery wall calendar beside the front-left door jamb (direct quad facing +x so texture always shows!)
dm2.face([(-1.285, -1.52, 1.48), (-1.285, -1.16, 1.48), (-1.285, -1.16, 1.88), (-1.285, -1.52, 1.88)],
         (1, 0, 0), CAL_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)

# Flush-mount trailer ceiling lamps with YELLOWED FLAT ACRYLIC COVERS + tarnished brass center clips!
for ly in (-2.95, 0.25, 3.25):
    dm2.box((-0.24, ly - 0.24, H - 0.045), (0.24, ly + 0.24, H), STEEL, (164, 146, 102))   # tarnished brass rim
    dm2.face([(-0.20, ly - 0.20, H - 0.048), (0.20, ly - 0.20, H - 0.048),
              (0.20, ly + 0.20, H - 0.048), (-0.20, ly + 0.20, H - 0.048)],
             (0, 0, -1), LAMP_T, (255, 244, 210), fit=True, light=1.55)
    dm2.rod((0.0, ly, H - 0.056), (0.0, ly, H - 0.046), 0.018, STEEL, BRASS, sides=8)
dm2.make()

# Framed real game map of Red County / Montgomery on the partition wall facing the living area!
sets.picture(p, (0.76, PART_Y0, F), 270, image=pictures.state_map((600, -400), (2000, 800), (512, 384)),
             width=0.46, height=0.35, z=1.62, mount=0.022, frame=WOOD_DARK)

# ---------------------------------------------------------------------------------------------------- music (by hand, K-DST)
# Radio sits at (0.82..1.10, 0.96..1.38, F+0.86..1.08) on the +x kitchen counter
music.add(p, 'radio', (0.78, 1.17, F + 0.97), 'K-DST', hours=(0, 0), volume=0.4, reach=11.0)

# ---------------------------------------------------------------------------------------------------- zone INI (no Audio=, no [Crowd.])
ANGLE = math.degrees(math.atan2(new_b.rows[0, 1], new_b.rows[0, 0]))
box_ini = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, -4.90, F - 0.2), *local(X1, 4.92, H + 0.2))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.TrailerMontgomery]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box_ini, ANGLE % 360)

# ---------------------------------------------------------------------------------------------------- moving residents (life.Home)
h = life.Home(p)
h.point('street', -2.55, DOOR_C, GROUND)        # foot of the steps on flat dirt
h.point('entry', -0.45, DOOR_C, F)              # inside the door
h.point('tv_spot', -0.25, -2.05, F)             # clear aisle between TV & fridge
h.point('chair_app', -0.18, -2.85, F)            # clear approach straight in front of folding chair (between chair & table!)
h.point('dinette', -0.42, -3.45, F)             # clear aisle beside folding table
h.point('kitchen', 0.12, -0.82, F)              # facing sink & stove
h.point('counter', 0.12, 1.10, F)               # in front of radio & breadbox
h.point('hall', 0.0, 1.45, F)                   # lined up cleanly with partition doorway
h.point('bedroom', 0.0, 2.75, F)                # inside bedroom nook

h.link('street', 'entry', 'tv_spot', 'dinette')
h.link('tv_spot', 'chair_app')
h.link('entry', 'kitchen', 'counter', 'hall', 'bedroom')

# Spots (with heights matching trailer furniture: bench 0.45 m, folding chair 0.45 m, bed 0.56 m)
h.spot('bench_eat', 'dinette', (0.28, -4.18), (0, 1), 'at_table', F, up=0.08)        # seated at folding table on bench
h.spot('bench_sit', 'dinette', (-0.65, -4.18), (0, 1), 'sit', F, up=0.08)            # west end of bench
h.spot('chair_eat', 'chair_app', (0.65, -2.28), (0, -1), 'eat', F, up=0.08)          # folding chair facing bench/table
h.spot('sink', 'kitchen', (0.20, -0.82), (1, 0), 'wash', F)
h.spot('stove', 'kitchen', (0.20, 0.13), (1, 0), 'stand', F)
h.spot('radio', 'counter', (0.20, 1.15), (1, 0), 'look', F)
h.spot('sleep_dwight', 'bedroom', (0.28, 3.74), (0, -1), 'sleep_right', F, up=-0.15)
h.spot('sleep_brenda', 'bedroom', (0.28, 4.34), (0, -1), 'sleep_left', F, up=-0.15)

# Away points down the dirt trailer-park lane (out of sight behind neighboring trailers!)
h.away(-10.5, -10.5, GROUND)
h.away(-10.5, 11.5, GROUND)

# 3 locals: Dwight (161), Brenda (198), neighbor Earl (160) — no two share the same sole spot at any hour!
h.person(161, 'man', {0: 'sleep_dwight', 6: 'sink', 7: 'bench_eat', 8: 'out', 17: 'radio', 18: 'bench_eat', 20: 'bench_sit', 23: 'sleep_dwight'})
h.person(198, 'woman', {0: 'sleep_brenda', 7: 'stove', 8: 'sink', 10: 'out', 15: 'radio', 17: 'stove', 19: 'bench_sit', 20: 'sink', 22: 'sleep_brenda'})
h.person(160, 'man', {0: 'out', 16: 'bench_sit', 18: 'chair_eat', 20: 'out'})

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(-3.2, DOOR_C, GROUND + 0.3)
p.opening((-1.40, DOOR_Y0, F), (X0, DOOR_Y1, DOOR_TOP), axis=0)
for a, b, z0, z1 in LEFT_WINS:
    p.opening((-1.40, a, z0), (X0, b, z1), axis=0)
for a, b, z0, z1 in RIGHT_WINS:
    p.opening((X1, a, z0), (1.40, b, z1), axis=0)
p.opening((FRONT_WIN[0], -5.00, FRONT_WIN[2]), (FRONT_WIN[1], -4.52, FRONT_WIN[3]), axis=1)
p.opening((REAR_WIN[0], 4.66, REAR_WIN[2]), (REAR_WIN[1], 5.00, REAR_WIN[3]), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'door inside': (-0.45, DOOR_C),
    'dinette aisle': (-0.35, -3.15),
    'tv corner': (-0.25, -2.05),
    'kitchen sink': (0.12, -0.82),
    'stove': (0.12, 0.13),
    'radio counter': (0.12, 1.10),
    'hallway': (0.0, 1.45),
    'bedroom': (0.0, 2.75),
}.items()}

EYES = [local(*q) for q in (
    (-0.45, DOOR_C, F + 1.55), (-0.35, -3.15, F + 1.55), (-0.25, -2.05, F + 1.55),
    (0.12, -0.82, F + 1.55), (0.12, 1.10, F + 1.55), (0.0, 2.75, F + 1.55),
)]


def look(eye, target, size=(1280, 800), fov=78, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-10.8, -1.8, 1.8), (-1.2, -0.6, 1.55), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((0.0, 0.0, 14.5), (0.0, 0.02, 0.0), (1280, 800), 52, cut=new_b.position[2] + 2.55)
    above.save(os.path.join(folder, 'above.png'))
    # Inside 1: looking from the entry/hall toward the front dinette, bench, folding table & TV
    inside_1 = look((-0.10, 0.25, F + 1.55), (0.20, -3.65, F + 0.90), (1280, 800), 84)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    # Inside 2: looking from the front dinette back through the galley kitchen into the rear bedroom
    inside_2 = look((-0.42, -3.55, F + 1.55), (0.15, 2.60, F + 1.05), (1280, 800), 84)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    # Bonus bedroom close-up
    bed_v = look((0.0, 2.15, F + 1.55), (0.10, 4.10, F + 0.75), (1280, 800), 82)
    bed_v.save(os.path.join(folder, 'bedroom.png'))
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
