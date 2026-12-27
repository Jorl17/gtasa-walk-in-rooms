"""Family house with small children in Dillimore: sw_bigburb_04d at 740.16, -500.97.

A cheerful, lived-in 1992 suburban ranch home for a young family with small children (two parents inside; the game has
no children). Six connected rooms matching every exterior door and window of sw_bigburb_04d:
  - Front Living Room (east front wing): coat hooks, entry bench, tiny sneakers, backpack, sofa, armchair, coffee table
    with wooden blocks and crayons, TV on stand, colorful area rug, framed family drawings & map.
  - Open Kitchen & Dining Room (south main wing): retro green kitchen with tap, cooker rings/knobs, fridge covered in
    kids' crayon drawings and magnets, oak dining table with 4 chairs + wooden high chair, sunny SW play nook with
    patchwork rug, open toy box, wooden train track, and rocking chair.
  - Compact Family Bathroom (west middle): tub, toilet, basin with taps, mirror, tiled walls, kids' step stool.
  - Sunny Hallway & Laundry (east middle): washer, laundry basket, bookshelf, family photos & House Rules chalkboard.
  - Kids' Bedroom & Playroom (north main wing): toddler crib with slats & quilt, twin bed with plaid quilt, low drawing
    table with two tiny stools, block tower, play rug, bookshelf, clothesline of kids' crayon drawings.
  - Back Mudroom (north-east deck entry): bench, rain boots, coat hooks, red wooden pull wagon, doormat.

sw_bigburb_04d appears twice on the map (x=740.16 and x=815.16), so we give our building its own model number
(ar_famburb04d) and swap only this instance via [Map] Swap=.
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

p = Place('FamilyDillimore', 'sw_bigburb_04d', (744, -501), 101700, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# ---------------------------------------------------------------------------------------------------- building bounds
# Local outer faces measured from sw_bigburb_04d (aligned with world axes, pos = 740.156, -500.969, 16.328):
#   Main wing:  x = -6.300 .. 1.805, y = -7.999 .. 9.001
#   Front wing: x =  1.805 .. 6.532, y = -7.999 .. -0.999
# Both porches (front south porch and back east deck) sit at z = 0.685, matching all window sills minus 74 cm!
F = 0.685
H = 3.22                 # 2.535 m ceiling height, safely inside lowest roof eaves (3.32 m)

OUT_W, OUT_E, OUT_FE = -6.300, 1.805, 6.532
OUT_S, OUT_FN, OUT_N = -7.999, -0.999, 9.001

X_W, X_E, X_FE = -6.14, 1.64, 6.37
Y_S, Y_FN, Y_N = -7.84, -1.16, 8.84

# Partition coordinates (interior wall thickness = 0.12 m, +/- 0.06 m around center)
WALL_K = 0.00            # Kitchen/Dining (south) vs Hallway/Bathroom (north)
WALL_B = -2.45           # Bathroom (west) vs Hallway (east)
WALL_H = 3.65            # Bathroom/Hallway (south) vs Kids' Room/Mudroom (north)
WALL_M = -0.45           # Kids' Room (west) vs Back Mudroom (east)

# Exact exterior window coordinates (sw_wind10), z = 1.422 .. 2.658
SILL, HEAD = 1.422, 2.658
WIN_SOUTH = [(-5.262, -3.285), (-1.210, 0.767), (4.095, 5.976)]     # W_S1, W_S2, W_S3
WIN_EAST_F = [(-5.473, -3.496)]                                     # W_E1 (front wing)
WIN_EAST_M = [(0.602, 2.579), (6.291, 8.172)]                       # W_E2 (hall), W_E3 (mudroom)
WIN_NORTH = [(-3.759, -2.906), (-1.712, -0.860)]                    # W_N1, W_N2 (kids' room)
WIN_WEST = [(-6.388, -4.411), (2.098, 2.960), (5.423, 7.399)]       # W_W1 (play/kitchen), W_W2 (bath), W_W3 (kids)

# Exact exterior door coordinates (sw_door13), recessed 10 cm, height 0.685 .. 2.658
DOOR_F_RAW = (2.563, 3.625, 2.658)
DOOR_F_C = (DOOR_F_RAW[0] + DOOR_F_RAW[1]) / 2                      # 3.094
DOOR_F = (DOOR_F_C - 0.445, DOOR_F_C + 0.445, F + 1.89)             # 0.89 x 1.89 clear for panel_low (0.95 x 1.92)

DOOR_B_RAW = (4.759, 5.821, 2.658)
DOOR_B_C = (DOOR_B_RAW[0] + DOOR_B_RAW[1]) / 2                      # 5.290
DOOR_B = (DOOR_B_C - 0.445, DOOR_B_C + 0.445, F + 1.89)             # 0.89 x 1.89 clear for panel_low (0.95 x 1.92)

# Interior doors (standard panel 0.95 x 2.10 -> clear opening 0.89 x 2.07)
DOOR_BATH = (0.85, 1.74, F, F + 2.07)                               # on x = WALL_B
DOOR_KIDS = (6.35, 7.24, F, F + 2.07)                               # on x = WALL_M

# Wide interior archways (openings without doors, >= 1.5 m wide)
ARCH_LIV = (-5.75, -2.05, F, F + 2.22)                              # between Living & Kitchen/Dining on x = 1.64
ARCH_HALL = (-1.75, 0.25, F, F + 2.22)                              # between Kitchen/Dining & Hallway on y = WALL_K
ARCH_MUD = (-0.20, 1.30, F, F + 2.22)                               # between Hallway & Back Mudroom on y = WALL_H

# ---------------------------------------------------------------------------------------------------- textures
p.texture('gun_ceiling1128', like=('genintint711_1', 'gun_ceiling1128'))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


CREAM = (246, 238, 220)
VANILLA = (244, 234, 208)
SAGE_WALL = (206, 226, 208)
SKY_WALL = (196, 220, 238)
AQUA_WALL = (214, 232, 232)
WHITE_TRIM = (242, 239, 232)
INK = (44, 38, 34)
TERRACOTTA = (192, 92, 64)
MUSTARD = (224, 178, 66)
CORNFLOWER = (72, 122, 168)
FOREST = (64, 118, 86)
MAPLE = (196, 152, 98)
MAPLE_DARK = (132, 88, 52)
FRAME_WIN = (232, 228, 216)
STEEL = sets.STEEL

# Warm honey-maple hardwood planks (living, dining, hallway, kids' room, mudroom)
rng = np.random.RandomState(21)
wood_arr = np.zeros((128, 128, 3), dtype=float)
wood_arr[:, :] = (188, 142, 90)
for y0 in range(0, 128, 16):
    shade = rng.uniform(-14, 14)
    wood_arr[y0:y0 + 16, :] += shade
    wood_arr[y0:y0 + 1, :] -= 32
    seam = (y0 * 3 + 27) % 128
    wood_arr[y0:y0 + 16, seam:seam + 1] -= 28
wood_arr += rng.normal(0, 3.5, (128, 128, 1))
WOOD_FLOOR = p.texture('fd_wood', Image.fromarray(np.clip(wood_arr, 0, 255).astype(np.uint8)), plain=True)

# Cheerful buttercream & sage-green checkerboard kitchen linoleum
kt = Image.new('RGB', (128, 128), (242, 236, 216))
dk = ImageDraw.Draw(kt)
dk.rectangle((0, 0, 63, 63), fill=(154, 186, 156))
dk.rectangle((64, 64, 127, 127), fill=(154, 186, 156))
for g in (0, 63, 64, 127):
    dk.line((0, g, 127, g), fill=(192, 192, 178))
    dk.line((g, 0, g, 127), fill=(192, 192, 178))
kn = np.random.RandomState(22).normal(0, 4, (128, 128, 1))
KITCH_FLOOR = p.texture('fd_ktile', Image.fromarray(np.clip(np.asarray(kt) + kn, 0, 255).astype(np.uint8)), plain=True)

# Pale aqua & white bathroom ceramic tile
bt = Image.new('RGB', (128, 128), (236, 240, 240))
db = ImageDraw.Draw(bt)
for r in range(4):
    for c in range(4):
        if (r + c) % 2 == 0:
            db.rectangle((c * 32, r * 32, c * 32 + 31, r * 32 + 31), fill=(182, 214, 220))
for g in range(0, 128, 32):
    db.line((0, g, 127, g), fill=(152, 172, 176))
    db.line((g, 0, g, 127), fill=(152, 172, 176))
bn = np.random.RandomState(23).normal(0, 3, (128, 128, 1))
BATH_FLOOR = p.texture('fd_btile', Image.fromarray(np.clip(np.asarray(bt) + bn, 0, 255).astype(np.uint8)), plain=True)

# Subtle matte plaster / painted surface texture (shared across walls, trim, toys, furniture)
paint_arr = np.random.RandomState(24).normal(242, 3, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('fd_paint', Image.fromarray(np.clip(paint_arr, 0, 255).astype(np.uint8)), plain=True)
# Dedicated matte plaster ceiling texture so ceiling != floor/wall texture check passes cleanly
ceil_arr = np.random.RandomState(25).normal(246, 2.5, (64, 64, 1)).repeat(3, 2)
CEIL_T = p.texture('fd_ceil', Image.fromarray(np.clip(ceil_arr, 0, 255).astype(np.uint8)), plain=True)

# Colorful woven rugs (never look like dirt!)
def make_rug(name, bg, stripes, border):
    img = Image.new('RGB', (256, 256), bg)
    d = ImageDraw.Draw(img)
    d.rectangle((6, 6, 249, 249), outline=border, width=10)
    d.rectangle((22, 22, 233, 233), outline=CREAM, width=4)
    for y, h, col in stripes:
        d.rectangle((28, y, 227, y + h), fill=col)
    arr = np.asarray(img, float) + np.random.RandomState(hash(name) % 1000).normal(0, 5, (256, 256, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)

RUG_LIV = make_rug('fd_rugliv', (206, 108, 76), [
    (44, 18, (236, 212, 152)), (82, 24, (74, 118, 138)), (126, 24, (242, 228, 198)),
    (170, 24, (74, 118, 138)), (210, 14, (236, 212, 152)),
], (124, 62, 46))

RUG_PLAY = make_rug('fd_rugplay', (86, 148, 186), [
    (36, 26, (238, 200, 74)), (78, 26, (214, 96, 82)), (120, 26, (112, 178, 112)),
    (162, 26, (238, 200, 74)), (202, 22, (214, 96, 82)),
], (48, 86, 126))

# Single 512x512 atlas of kids' crayon drawings + family chalkboard rules (only 1 texture / draw call!)
atlas = Image.new('RGB', (512, 512), (248, 244, 234))
da = ImageDraw.Draw(atlas)

# Q1 (top-left 0..255, 0..255): House, smiling sun, stick-figure family "MOM DAD ME SAM"
da.rectangle((4, 4, 251, 251), fill=(252, 249, 240), outline=(212, 204, 188), width=3)
da.ellipse((190, 18, 236, 64), fill=(250, 216, 66), outline=(232, 158, 32), width=3)
for ang in range(0, 360, 45):
    rr = math.radians(ang)
    da.line((213 + 27 * math.cos(rr), 41 + 27 * math.sin(rr), 213 + 36 * math.cos(rr), 41 + 36 * math.sin(rr)), fill=(236, 168, 36), width=3)
da.rectangle((0, 176, 255, 255), fill=(116, 188, 92))
da.rectangle((30, 118, 118, 182), fill=(242, 226, 156), outline=(92, 62, 42), width=4)
da.polygon([(22, 118), (74, 72), (126, 118)], fill=(208, 76, 64), outline=(112, 38, 32))
da.rectangle((62, 142, 84, 182), fill=(118, 76, 48))
da.rectangle((42, 132, 56, 148), fill=(138, 198, 236), outline=(72, 112, 148), width=2)
# 4 stick figures: Dad, Mom, kid1, kid2
for fx, tall, shirt in ((144, 52, (62, 118, 196)), (172, 48, (218, 92, 128)), (198, 32, (238, 182, 52)), (222, 26, (92, 176, 112))):
    top = 186 - tall
    da.ellipse((fx - 8, top, fx + 8, top + 16), fill=(244, 212, 178), outline=(56, 42, 34), width=2)
    da.line((fx, top + 16, fx, 172), fill=shirt, width=5)
    da.line((fx - 10, top + 24, fx + 10, top + 24), fill=shirt, width=3)
    da.line((fx, 172, fx - 7, 188), fill=(56, 42, 34), width=3)
    da.line((fx, 172, fx + 7, 188), fill=(56, 42, 34), width=3)
da.text((128, 224), 'MY FAMILY', font=font(28, 'comicsansms' if os.path.exists('C:/Windows/Fonts/comicsansms.ttf') else 'comicbd'), fill=(64, 92, 168), anchor='mm')

# Q2 (top-right 256..511, 0..255): Rainbow & green crayon dinosaur
da.rectangle((260, 4, 507, 251), fill=(252, 249, 240), outline=(212, 204, 188), width=3)
for idx, col in enumerate(((226, 72, 62), (242, 148, 48), (248, 218, 66), (86, 184, 94), (72, 134, 216))):
    pad = 16 + idx * 11
    da.arc((268 + pad, 20 + pad, 500 - pad, 210), 180, 360, fill=col, width=10)
# Friendly green dinosaur body + long neck + tail
da.ellipse((326, 148, 434, 206), fill=(88, 172, 84), outline=(44, 98, 42), width=3)
da.line((418, 162, 446, 108), fill=(88, 172, 84), width=18)
da.ellipse((432, 92, 474, 122), fill=(88, 172, 84), outline=(44, 98, 42), width=3)
da.ellipse((452, 99, 460, 107), fill=(32, 32, 32))
da.polygon([(332, 172), (278, 198), (334, 196)], fill=(88, 172, 84))
for lx in (348, 372, 398, 418):
    da.rectangle((lx - 5, 196, lx + 5, 224), fill=(72, 148, 70))
da.text((384, 238), 'ROAR!', font=font(24, 'comicbd'), fill=(204, 68, 52), anchor='mm')

# Q3 (bottom-left 0..255, 256..511): Blue truck, red flower & clouds
da.rectangle((4, 260, 251, 507), fill=(252, 249, 240), outline=(212, 204, 188), width=3)
da.rectangle((0, 444, 255, 511), fill=(116, 188, 92))
da.ellipse((34, 286, 98, 322), fill=(198, 228, 248))
da.ellipse((62, 276, 118, 316), fill=(198, 228, 248))
da.rectangle((42, 368, 162, 426), fill=(68, 136, 212), outline=(36, 72, 122), width=3)
da.rectangle((112, 336, 168, 372), fill=(68, 136, 212), outline=(36, 72, 122), width=3)
da.rectangle((122, 344, 158, 366), fill=(224, 240, 252))
for wx in (70, 142):
    da.ellipse((wx - 20, 408, wx + 20, 448), fill=(46, 46, 52))
    da.ellipse((wx - 8, 420, wx + 8, 436), fill=(218, 218, 222))
# Red flower
da.line((208, 388, 208, 456), fill=(62, 148, 62), width=5)
for ang in range(0, 360, 60):
    rr = math.radians(ang)
    px, py = 208 + 16 * math.cos(rr), 378 + 16 * math.sin(rr)
    da.ellipse((px - 9, py - 9, px + 9, py + 9), fill=(226, 78, 98))
da.ellipse((199, 369, 217, 387), fill=(248, 214, 62))
da.text((128, 480), 'BEEP BEEP', font=font(24, 'comicbd'), fill=(52, 88, 152), anchor='mm')

# Q4 (bottom-right 256..511, 256..511): "HOUSE RULES" chalkboard (the ONE small family joke!)
da.rectangle((260, 260, 507, 507), fill=(38, 48, 42), outline=(146, 102, 60), width=10)
da.text((384, 300), 'HOUSE RULES', font=font(26, 'arialbd'), fill=(242, 214, 118), anchor='mm')
da.line((284, 322, 484, 322), fill=(242, 214, 118), width=2)
for i, line in enumerate((
    '1. No crayons on',
    '   the cat.',
    '2. Dinosaurs live',
    '   on the shelf.',
    '3. Shoes OFF',
    '   (yes, Dad!)',
)):
    da.text((284, 348 + i * 24), line, font=font(19, 'comicbd'), fill=(240, 240, 228), anchor='lm')

ART_T = p.texture('fd_art', atlas)

# UV slices for the 4 quadrants of fd_art
ART_FAMILY = [(0.02, 0.48), (0.48, 0.48), (0.48, 0.02), (0.02, 0.02)]
ART_DINO   = [(0.52, 0.48), (0.98, 0.48), (0.98, 0.02), (0.52, 0.02)]
ART_TRUCK  = [(0.02, 0.98), (0.48, 0.98), (0.48, 0.52), (0.02, 0.52)]
ART_RULES  = [(0.52, 0.98), (0.98, 0.98), (0.98, 0.52), (0.52, 0.52)]

# Ribbed welcome mat texture
mat_img = Image.new('RGB', (64, 64), (112, 82, 56))
dmt = ImageDraw.Draw(mat_img)
for i in range(2, 64, 8):
    dmt.rectangle((0, i, 63, i + 3), fill=(76, 54, 36))
MAT_T = p.texture('fd_mat', mat_img, plain=True)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, tex, tile_sz, light=1.0, col=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), tex, col, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, upper_col, lower_col=WHITE_TRIM, lower_h=0.95, holes=(), skirt=True, dado=True):
    bands = ((F, F + lower_h, PAINT, 1.0, lower_col), (F + lower_h, H, PAINT, 1.0, upper_col))
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for low, high, tex, tsz, col in bands:
        for u0, u1 in zip(cuts, cuts[1:]):
            gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
            z = low
            for g0, g1 in gaps + [(high, high)]:
                z1 = min(g0, high)
                if z1 - z > 0.005:
                    pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                    m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, tex, col, tsz)
                z = max(z, g1)
    # Dado rail, white skirting board, and cornice (skip buried back/floor/ceiling/end faces to save triangles)
    back = ('x' if facing > 0 else 'X') if axis == 0 else ('y' if facing > 0 else 'Y')
    ends = 'yY' if axis == 0 else 'xX'
    rails = [(H - 0.07, H, WHITE_TRIM, 0.02, back + 'Z' + ends)]
    if dado:
        rails.append((F + lower_h - 0.02, F + lower_h + 0.03, WHITE_TRIM, 0.02, back + ends))
    if skirt:
        rails.append((F, F + 0.10, WHITE_TRIM, 0.018, back + 'z' + ends))
    for z0, z1, col, thick, skip in rails:
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PAINT, col, skip=skip)


def solid_wall(axis, at, a0, a1, out, holes=(), thick=0.10):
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


# Floors per room
flat(X_E, Y_S, X_FE, Y_FN, F, True, WOOD_FLOOR, 1.1)          # Front Living Room
flat(X_W, Y_S, X_E, WALL_K, F, True, KITCH_FLOOR, 0.90)       # Kitchen & Dining (warm sage/cream checker)
flat(X_W, WALL_K, WALL_B, WALL_H, F, True, BATH_FLOOR, 0.85)  # Compact Bathroom
flat(WALL_B, WALL_K, X_E, WALL_H, F, True, WOOD_FLOOR, 1.1)   # Sunny Hallway & Laundry
flat(X_W, WALL_H, WALL_M, Y_N, F, True, WOOD_FLOOR, 1.1)      # Kids' Bedroom & Playroom
flat(WALL_M, WALL_H, X_E, Y_N, F, True, WOOD_FLOOR, 1.1)      # Back Mudroom

# Door thresholds extending cleanly out to exterior wall planes without poking onto porch!
flat(DOOR_F_RAW[0], OUT_S, DOOR_F_RAW[1], Y_S, F, True, WOOD_FLOOR, 1.1)
flat(X_E, DOOR_B_RAW[0], OUT_E, DOOR_B_RAW[1], F, True, WOOD_FLOOR, 1.1)

# Solid floor collision under entire L-shape + door thresholds extending well onto porches (sits flush at F)
m.solid((X_W - 0.16, Y_S - 0.16, F - 0.15), (X_E + 0.16, Y_N + 0.16, F))
m.solid((X_E, Y_S - 0.16, F - 0.15), (X_FE + 0.16, Y_FN + 0.16, F))
m.solid((DOOR_F_RAW[0] - 0.05, OUT_S - 0.35, F - 0.15), (DOOR_F_RAW[1] + 0.05, Y_S + 0.05, F))
m.solid((X_E - 0.05, DOOR_B_RAW[0] - 0.05, F - 0.15), (OUT_E + 0.35, DOOR_B_RAW[1] + 0.05, F))

# Ceilings (hallway, bathroom, kids' room get painted plaster; living/kitchen/mudroom get sets.ceiling variety below!)
flat(X_W, WALL_K, X_E, WALL_H, H, False, CEIL_T, 1.5, light=1.10, col=(248, 242, 228))
flat(X_W, WALL_H, WALL_M, Y_N, H, False, CEIL_T, 1.5, light=1.10, col=(248, 242, 228))

# --- Exterior walls (interior faces) ---
# West wall (x = X_W): kitchen/dining (sage) | bath (aqua) | kids' room (sky blue)
wall(0, X_W, Y_S, WALL_K, 1, SAGE_WALL, holes=[(a, b, SILL, HEAD) for a, b in WIN_WEST if b < WALL_K])
wall(0, X_W, WALL_K, WALL_H, 1, AQUA_WALL, lower_col=(218, 232, 234), lower_h=1.20, holes=[(a, b, SILL, HEAD) for a, b in WIN_WEST if WALL_K < a < WALL_H])
wall(0, X_W, WALL_H, Y_N, 1, SKY_WALL, holes=[(a, b, SILL, HEAD) for a, b in WIN_WEST if a > WALL_H])
solid_wall(0, X_W, Y_S, Y_N, -1, [(a, b, SILL, HEAD) for a, b in WIN_WEST])

# North wall (y = Y_N): kids' room (sky blue) | mudroom (vertical boards wall_finish)
wall(1, Y_N, X_W, WALL_M, -1, SKY_WALL, holes=[(a, b, SILL, HEAD) for a, b in WIN_NORTH])
wall(1, Y_N, WALL_M, X_E, -1, VANILLA, skirt=False, dado=False)
solid_wall(1, Y_N, X_W, X_E, 1, [(a, b, SILL, HEAD) for a, b in WIN_NORTH])

# East wall of main wing (x = X_E, from WALL_K to Y_N): hallway & mudroom (vanilla)
east_m_holes = [(a, b, SILL, HEAD) for a, b in WIN_EAST_M] + [(DOOR_B[0], DOOR_B[1], F, DOOR_B[2])]
wall(0, X_E, WALL_K, Y_N, -1, VANILLA, holes=east_m_holes)
solid_wall(0, X_E, WALL_K, Y_N, 1, east_m_holes)

# North wall of front wing (y = Y_FN, x = X_E to X_FE): living room (stripe wallpaper wall_finish)
wall(1, Y_FN, X_E, X_FE, -1, VANILLA, skirt=False, dado=False)
solid_wall(1, Y_FN, X_E, X_FE, 1)

# East wall of front wing (x = X_FE, y = Y_S to Y_FN): living room (vanilla)
wall(0, X_FE, Y_S, Y_FN, -1, VANILLA, holes=[(a, b, SILL, HEAD) for a, b in WIN_EAST_F])
solid_wall(0, X_FE, Y_S, Y_FN, 1, [(a, b, SILL, HEAD) for a, b in WIN_EAST_F])

# South wall (y = Y_S): kitchen/dining (sage) | living room (vanilla)
wall(1, Y_S, X_W, X_E, 1, SAGE_WALL, holes=[(a, b, SILL, HEAD) for a, b in WIN_SOUTH if b < X_E])
wall(1, Y_S, X_E, X_FE, 1, VANILLA, holes=[(a, b, SILL, HEAD) for a, b in WIN_SOUTH if a > X_E] + [(DOOR_F[0], DOOR_F[1], F, DOOR_F[2])])
solid_wall(1, Y_S, X_W, X_FE, -1, [(a, b, SILL, HEAD) for a, b in WIN_SOUTH] + [(DOOR_F[0], DOOR_F[1], F, DOOR_F[2])])

# --- Interior partition walls (double-sided with solid core & trim reveals!) ---
def partition(axis, center, a0, a1, col_neg, col_pos, holes=(), lower_neg=WHITE_TRIM, lower_pos=WHITE_TRIM, lh_neg=0.95, lh_pos=0.95):
    half = 0.06
    wall(axis, center - half, a0, a1, -1, col_neg, lower_col=lower_neg, lower_h=lh_neg, holes=holes)
    wall(axis, center + half, a0, a1, 1, col_pos, lower_col=lower_pos, lower_h=lh_pos, holes=holes)
    solid_wall(axis, center - half, a0, a1, 1, holes=holes, thick=0.12)
    # Trim the inner edges/headers of every doorway/archway
    for h0, h1, z0, z1 in holes:
        if axis == 0:
            m.box((center - half, h0 - 0.02, z0), (center + half, h0 + 0.005, z1), PAINT, WHITE_TRIM)
            m.box((center - half, h1 - 0.005, z0), (center + half, h1 + 0.02, z1), PAINT, WHITE_TRIM)
            m.box((center - half, h0 - 0.02, z1 - 0.005), (center + half, h1 + 0.02, z1 + 0.03), PAINT, WHITE_TRIM)
        else:
            m.box((h0 - 0.02, center - half, z0), (h0 + 0.005, center + half, z1), PAINT, WHITE_TRIM)
            m.box((h1 - 0.005, center - half, z0), (h1 + 0.02, center + half, z1), PAINT, WHITE_TRIM)
            m.box((h0 - 0.02, center - half, z1 - 0.005), (h1 + 0.02, center + half, z1 + 0.03), PAINT, WHITE_TRIM)

# Kitchen/Dining vs Bathroom+Hallway (y = WALL_K = 0.00)
partition(1, WALL_K, X_W, WALL_B, SAGE_WALL, AQUA_WALL, lh_pos=1.20)
partition(1, WALL_K, WALL_B, X_E, SAGE_WALL, VANILLA, holes=[ARCH_HALL])
# Living vs Kitchen/Dining wide archway wall (x = X_E = 1.64, y = Y_S..WALL_K — leaves a huge 3.7 m archway!)
# Solid capped piers & header beam so zero one-sided faces exist
partition(0, X_E, Y_S, ARCH_LIV[0], SAGE_WALL, VANILLA)
partition(0, X_E, ARCH_LIV[1], WALL_K, SAGE_WALL, VANILLA)
m.box((X_E - 0.06, ARCH_LIV[0] - 0.01, F), (X_E + 0.06, ARCH_LIV[0] + 0.01, H), PAINT, WHITE_TRIM)
m.box((X_E - 0.06, ARCH_LIV[1] - 0.01, F), (X_E + 0.06, ARCH_LIV[1] + 0.01, H), PAINT, WHITE_TRIM)
m.box((X_E - 0.06, ARCH_LIV[0], ARCH_LIV[3]), (X_E + 0.06, ARCH_LIV[1], H), PAINT, WHITE_TRIM, solid=True)
# Bathroom vs Hallway (x = WALL_B = -2.45, y = WALL_K..WALL_H)
partition(0, WALL_B, WALL_K, WALL_H, AQUA_WALL, VANILLA, holes=[DOOR_BATH], lh_neg=1.20)
# Bathroom/Hallway vs Kids' Room/Mudroom (y = WALL_H = 3.65)
# Bathroom north wall uses plain tile backdrop (no protruding dado rail across mirror/towel!)
wall(1, WALL_H - 0.06, X_W, WALL_B, -1, AQUA_WALL, lower_col=(218, 232, 234), lower_h=0.01, skirt=False)
wall(1, WALL_H + 0.06, X_W, WALL_B, 1, SKY_WALL)
solid_wall(1, WALL_H - 0.06, X_W, WALL_B, 1, thick=0.12)
partition(1, WALL_H, WALL_B, WALL_M, VANILLA, SKY_WALL)
partition(1, WALL_H, WALL_M, X_E, VANILLA, VANILLA, holes=[ARCH_MUD])
# Kids' Room vs Back Mudroom (x = WALL_M = -0.45, y = WALL_H..Y_N)
partition(0, WALL_M, WALL_H, Y_N, SKY_WALL, VANILLA, holes=[DOOR_KIDS])

# Exterior door jamb fills inside thick wall reveal (so panel_low sits snugly in 0.89 x 1.89 clear hole)
# Front door (y = OUT_S..Y_S)
m.box((DOOR_F_RAW[0] - 0.01, OUT_S, F - 0.01), (DOOR_F[0], Y_S - 0.02, DOOR_F_RAW[2] + 0.01), PAINT, WHITE_TRIM, solid=True)
m.box((DOOR_F[1], OUT_S, F - 0.01), (DOOR_F_RAW[1] + 0.01, Y_S - 0.02, DOOR_F_RAW[2] + 0.01), PAINT, WHITE_TRIM, solid=True)
m.box((DOOR_F[0], OUT_S, DOOR_F[2]), (DOOR_F[1], Y_S - 0.02, DOOR_F_RAW[2] + 0.01), PAINT, WHITE_TRIM, solid=True)
# Back door (x = X_E..OUT_E)
m.box((X_E + 0.02, DOOR_B_RAW[0] - 0.01, F - 0.01), (OUT_E, DOOR_B[0], DOOR_B_RAW[2] + 0.01), PAINT, WHITE_TRIM, solid=True)
m.box((X_E + 0.02, DOOR_B[1], F - 0.01), (OUT_E, DOOR_B_RAW[1] + 0.01, DOOR_B_RAW[2] + 0.01), PAINT, WHITE_TRIM, solid=True)
m.box((X_E + 0.02, DOOR_B[0], DOOR_B[2]), (OUT_E, DOOR_B[1], DOOR_B_RAW[2] + 0.01), PAINT, WHITE_TRIM, solid=True)

m.make()

# ---------------------------------------------------------------------------------------------------- windows & curtains
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, pane_at, inner, into, drape_col=None):
    """Real see-through window matching sw_wind10 exactly, with white muntin grid, oak sill, and fitted side drapes."""
    def box(u0, u1, w0, w1, deep=0.035, at=pane_at, col=FRAME_WIN):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, PAINT, col)

    # Outer sash + horizontal/vertical mullion matching the 2x2 / 3x2 house look
    box(a0, a1, SILL, SILL + 0.045)
    box(a0, a1, HEAD - 0.045, HEAD)
    box(a0, a0 + 0.045, SILL, HEAD)
    box(a1 - 0.045, a1, SILL, HEAD)
    mid_z = (SILL + HEAD) / 2
    box(a0, a1, mid_z - 0.018, mid_z + 0.018, deep=0.022)
    if a1 - a0 > 1.3:
        mid_u = (a0 + a1) / 2
        box(mid_u - 0.018, mid_u + 0.018, SILL, HEAD, deep=0.022)

    # Clear glass pane
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    normal = (into, 0, 0) if axis == 0 else (0, into, 0)
    glass.mesh.face([pt(a0, SILL), pt(a1, SILL), pt(a1, HEAD), pt(a0, HEAD)], normal,
                    'a51_glass', (218, 228, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, SILL], [0, 0, HEAD]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)

    # Interior wooden windowsill
    low, high = [0, 0, SILL - 0.035], [0, 0, SILL + 0.008]
    low[axis], high[axis] = sorted((inner, inner + 0.065 * into))
    low[1 - axis], high[1 - axis] = a0 - 0.05, a1 + 0.05
    frames.mesh.box(low, high, WOOD_FLOOR, (226, 206, 174))

    # Fitted fabric side drapes + wooden curtain rod (never cross the clear glass center!)
    if drape_col:
        rod_at = inner + 0.065 * into
        low, high = [0, 0, HEAD + 0.06], [0, 0, HEAD + 0.095]
        low[axis], high[axis] = rod_at - 0.018, rod_at + 0.018
        low[1 - axis], high[1 - axis] = a0 - 0.14, a1 + 0.14
        frames.mesh.box(low, high, PAINT, MAPLE_DARK)
        dw = min(0.22, (a1 - a0) * 0.22)
        for u0, u1 in ((a0 - 0.10, a0 + dw * 0.55), (a1 - dw * 0.55, a1 + 0.10)):
            low, high = [0, 0, SILL - 0.18], [0, 0, HEAD + 0.06]
            low[axis], high[axis] = sorted((inner + 0.025 * into, inner + 0.09 * into))
            low[1 - axis], high[1 - axis] = u0, u1
            frames.mesh.box(low, high, PAINT, drape_col)


for a, b in WIN_SOUTH:
    build_window(1, a, b, OUT_S + 0.06, Y_S, 1, drape_col=(236, 206, 128) if b < X_E else (196, 108, 82))
for a, b in WIN_EAST_F:
    build_window(0, a, b, OUT_FE - 0.06, X_FE, -1, drape_col=(196, 108, 82))
for a, b in WIN_EAST_M:
    build_window(0, a, b, OUT_E - 0.06, X_E, -1, drape_col=(228, 220, 198))
for a, b in WIN_NORTH:
    build_window(1, a, b, OUT_N - 0.06, Y_N, -1, drape_col=(104, 158, 206))
for a, b in WIN_WEST:
    col = (236, 206, 128) if b < WALL_K else ((218, 234, 234) if a < WALL_H else (104, 158, 206))
    build_window(0, a, b, OUT_W + 0.06, X_W, 1, drape_col=col)

frames.mesh.make()
glass.mesh.make(glass=True)

# ---------------------------------------------------------------------------------------------------- swinging doors
front_door = p.door('panel_low', (DOOR_F[0] - 0.03, OUT_S + 0.08, F), 0)       # hinge W, swings clear both ways!
back_door = p.door('panel_low', (OUT_E - 0.08, DOOR_B[0] - 0.03, F), 90)       # hinge S, swings clear both ways!
bath_door = p.door('panel', (WALL_B, DOOR_BATH[0] - 0.03, F), 90)              # hinge S, swings clear both ways!
kids_door = p.door('panel', (WALL_M, DOOR_KIDS[0] - 0.03, F), 90)              # hinge S, swings clear both ways!

# ---------------------------------------------------------------------------------------------------- cut & swap sw_bigburb_04d
# sw_bigburb_04d appears TWICE on the map (740.16 and 815.16), so we give OUR copy its own model number and swap it!
ROOM_MAIN = ((X_W - 0.02, Y_S - 0.02, F + 0.005), (X_E + 0.02, Y_N + 0.02, H + 0.08))
ROOM_FRONT = ((X_E - 0.02, Y_S - 0.02, F + 0.005), (X_FE + 0.02, Y_FN + 0.02, H + 0.08))

vis_holes = [
    ((DOOR_F_RAW[0], OUT_S - 0.001, F - 0.02), (DOOR_F_RAW[1], Y_S + 0.02, DOOR_F_RAW[2])),
    ((X_E - 0.02, DOOR_B_RAW[0], F - 0.02), (OUT_E + 0.001, DOOR_B_RAW[1], DOOR_B_RAW[2])),
]
vis_holes += [((a, OUT_S - 0.05, SILL), (b, Y_S + 0.02, HEAD)) for a, b in WIN_SOUTH]
vis_holes += [((X_FE - 0.02, a, SILL), (OUT_FE + 0.05, b, HEAD)) for a, b in WIN_EAST_F]
vis_holes += [((X_E - 0.02, a, SILL), (OUT_E + 0.05, b, HEAD)) for a, b in WIN_EAST_M]
vis_holes += [((a, Y_N - 0.02, SILL), (b, OUT_N + 0.05, HEAD)) for a, b in WIN_NORTH]
vis_holes += [((OUT_W - 0.05, a, SILL), (X_W + 0.02, b, HEAD)) for a, b in WIN_WEST]

col_holes = [
    ((DOOR_F_RAW[0], OUT_S - 0.15, F + 0.005), (DOOR_F_RAW[1], Y_S + 0.02, DOOR_F_RAW[2] + 0.02)),
    ((X_E - 0.02, DOOR_B_RAW[0], F + 0.005), (OUT_E + 0.15, DOOR_B_RAW[1], DOOR_B_RAW[2] + 0.02)),
]
col_holes += [((a, OUT_S - 0.15, SILL), (b, Y_S + 0.02, HEAD)) for a, b in WIN_SOUTH]
col_holes += [((X_FE - 0.02, a, SILL), (OUT_FE + 0.15, b, HEAD)) for a, b in WIN_EAST_F]
col_holes += [((X_E - 0.02, a, SILL), (OUT_E + 0.15, b, HEAD)) for a, b in WIN_EAST_M]
col_holes += [((a, Y_N - 0.02, SILL), (b, OUT_N + 0.15, HEAD)) for a, b in WIN_NORTH]
col_holes += [((OUT_W - 0.15, a, SILL), (X_W + 0.02, b, HEAD)) for a, b in WIN_WEST]

parts = []
for q in B.parts:
    q = cut.part(q, *ROOM_MAIN, **p.in_building(B))
    q = cut.part(q, *ROOM_FRONT, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Fill wall reveal faces with the house's own tanboard1 siding texture (drop door bottom faces so our WOOD_FLOOR thresholds don't overlap them)
TUV = 0.25


def _no_floor_face(part, z=F):
    keep = ~(part.v[part.t][:, :, 2].max(1) < z + 0.005)
    part.t = part.t[keep]
    part.mat = np.asarray(part.mat)[keep]
    return part


parts.append(_no_floor_face(cut.frame((DOOR_F_RAW[0], OUT_S, F), (DOOR_F_RAW[1], Y_S, DOOR_F_RAW[2]), 1, 'tanboard1', uv=TUV)))
parts.append(_no_floor_face(cut.frame((X_E, DOOR_B_RAW[0], F), (OUT_E, DOOR_B_RAW[1], DOOR_B_RAW[2]), 0, 'tanboard1', uv=TUV)))
for a, b in WIN_SOUTH:
    parts.append(cut.frame((a, OUT_S, SILL), (b, Y_S, HEAD), 1, 'tanboard1', uv=TUV))
for a, b in WIN_EAST_F:
    parts.append(cut.frame((X_FE, a, SILL), (OUT_FE, b, HEAD), 0, 'tanboard1', uv=TUV))
for a, b in WIN_EAST_M:
    parts.append(cut.frame((X_E, a, SILL), (OUT_E, b, HEAD), 0, 'tanboard1', uv=TUV))
for a, b in WIN_NORTH:
    parts.append(cut.frame((a, Y_N, SILL), (b, OUT_N, HEAD), 1, 'tanboard1', uv=TUV))
for a, b in WIN_WEST:
    parts.append(cut.frame((OUT_W, a, SILL), (X_W, b, HEAD), 0, 'tanboard1', uv=TUV))

solid = cut.collision(B.collision, *ROOM_MAIN, **p.in_building(B))
solid = cut.collision(solid, *ROOM_FRONT, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))

# Give OUR sw_bigburb_04d its own model number so the twin house at x=815.16 stays untouched!
old_b = B
new_b = scene.Thing(old_b.name, old_b.archive, old_b.position, old_b.rows, parts, solid, old_b.number, old_b.quaternion)
p.model(new_b, 'ar_famburb04d')
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (old_b.number, new_b.number, *old_b.position))
p.context[p.context.index(old_b)] = new_b
p.building = new_b
B = new_b

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'prop %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def art_card(mesh, pos, normal, uv, w, h, frame_col=None):
    """Flat crayon drawing / chalk notice mounted cleanly against a wall (normal points into room)."""
    x, y, z = pos
    nx, ny, nz = normal
    hw, hh = w / 2, h / 2
    if abs(nx) > 0.5:
        s = 1 if nx > 0 else -1
        q = [(x, y - hw * s, z - hh), (x, y + hw * s, z - hh), (x, y + hw * s, z + hh), (x, y - hw * s, z + hh)]
        if frame_col:
            mesh.box((x - 0.012 * s, y - hw - 0.03, z - hh - 0.03), (x + 0.008 * s, y + hw + 0.03, z + hh + 0.03), PAINT, frame_col)
    else:
        s = -1 if ny > 0 else 1
        q = [(x - hw * s, y, z - hh), (x + hw * s, y, z - hh), (x + hw * s, y, z + hh), (x - hw * s, y, z + hh)]
        if frame_col:
            mesh.box((x - hw - 0.03, y + 0.012 * s, z - hh - 0.03), (x + hw + 0.03, y - 0.008 * s, z + hh + 0.03), PAINT, frame_col)
    mesh.face(q, normal, ART_T, uv=uv, light=1.05)


def block_cluster(mesh, cx, cy, z):
    """Colorful wooden children's ABC building blocks scattered on a rug or table."""
    specs = [
        (-0.08, -0.04, 0.0, 0.055, (218, 72, 62)),
        (0.0, -0.05, 0.0, 0.055, (72, 146, 212)),
        (-0.04, 0.04, 0.0, 0.055, (238, 196, 62)),
        (-0.04, -0.045, 0.055, 0.05, (88, 174, 96)),
        (0.08, 0.05, 0.0, 0.05, (226, 128, 52)),
    ]
    for dx, dy, dz, sz, col in specs:
        mesh.box((cx + dx, cy + dy, z + dz), (cx + dx + sz, cy + dy + sz, z + dz + sz), PAINT, col)


def toy_truck(mesh, cx, cy, z, col=(218, 68, 56)):
    mesh.box((cx - 0.14, cy - 0.07, z + 0.035), (cx + 0.14, cy + 0.07, z + 0.11), PAINT, col)
    mesh.box((cx + 0.03, cy - 0.06, z + 0.11), (cx + 0.13, cy + 0.06, z + 0.18), PAINT, (242, 206, 72))
    for wx in (-0.09, 0.09):
        for wy in (-0.08, 0.08):
            mesh.rod((cx + wx, cy + wy - 0.015, z + 0.035), (cx + wx, cy + wy + 0.015, z + 0.035), 0.035, PAINT, (42, 42, 46), sides=6)


def boot_pair(mesh, cx, cy, z, col=(238, 196, 52)):
    for dy in (-0.06, 0.06):
        # Sole, rounded foot, and tall shaft
        mesh.box((cx - 0.075, cy + dy - 0.036, z), (cx + 0.10, cy + dy + 0.036, z + 0.022), PAINT, (52, 48, 44))
        mesh.box((cx - 0.072, cy + dy - 0.033, z + 0.022), (cx + 0.095, cy + dy + 0.033, z + 0.065), PAINT, col)
        mesh.box((cx - 0.072, cy + dy - 0.033, z + 0.065), (cx - 0.005, cy + dy + 0.033, z + 0.18), PAINT, col)
        mesh.box((cx - 0.076, cy + dy - 0.036, z + 0.165), (cx - 0.001, cy + dy + 0.036, z + 0.19), PAINT, (242, 238, 228))


def hanging_coat(mesh, hx, wy, top_z, col, length=0.46):
    """Simple hanging coat facing +y/-y along a wall with shoulders and sleeves."""
    s = -1 if wy < 0 else 1
    y0, y1 = sorted((wy, wy + 0.055 * s))
    mesh.box((hx - 0.07, y0, top_z - 0.06), (hx + 0.07, y1, top_z + 0.02), PAINT, col)
    mesh.box((hx - 0.11, y0, top_z - length), (hx + 0.11, y1, top_z - 0.05), PAINT, col)
    mesh.box((hx - 0.16, y0, top_z - 0.36), (hx - 0.10, y1, top_z - 0.08), PAINT, tuple(max(0, c - 18) for c in col))
    mesh.box((hx + 0.10, y0, top_z - 0.36), (hx + 0.16, y1, top_z - 0.08), PAINT, tuple(max(0, c - 18) for c in col))


# ---------------------------------------------------------------------------------------------------- 1. FRONT LIVING ROOM
# Accent wallpaper on north wall, cream plaster ceiling with moulding & rose, tall uplight floor lamp
sets.wall_finish(p, ((X_E + X_FE) / 2, Y_FN, F), 270, X_FE - X_E - 0.04, height=H - F,
                 style='paper', pattern='stripe', colour=(244, 236, 222), seed=1)
sets.ceiling(p, (X_E, Y_S), (X_FE, Y_FN), H, style='plaster', colour=(248, 242, 228), seed=1)
sets.standard_lamp(p, (6.02, -5.92, F), 0, style='uplight', colour=(250, 232, 192), seed=2)

# sets.Set.game uses yaw = facing - 270, so for model front -y:
#   facing 90 -> +y (north), 270 -> -y (south), 0 -> +x (east), 180 -> -x (west)
prop(1766, 4.90, -5.05, 90)       # sofa facing +y (north) toward TV at y=-1.55
prop(1767, 2.95, -3.45, 0)        # armchair facing +x (east) toward coffee table & TV
prop(2313, 4.90, -1.55, 270)      # TV stand against north wall facing -y (south)
prop(2318, 4.90, -1.55, 270, z=F + 0.64, collide=True)   # television facing -y (south) toward sofa, solid!

liv = sets.Set(p, 'living details', (0, 0, F), 270, 10)
lm = liv.mesh
# Colorful woven living room area rug
lm.face([(3.35, -4.60, 0.006), (6.05, -4.60, 0.006), (6.05, -2.05, 0.006), (3.35, -2.05, 0.006)],
        (0, 0, 1), RUG_LIV, fit=True)
# Oak coffee table in front of sofa (center 4.88, -3.45, real size 1.16 x 0.64 x 0.45 m)
lm.box((4.30, -3.77, 0.40), (5.46, -3.13, 0.45), PAINT, (212, 168, 114))
for lx in (4.36, 5.34):
    for ly in (-3.71, -3.25):
        lm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.40), PAINT, MAPLE_DARK)
block_cluster(lm, 4.62, -3.48, 0.45)
toy_truck(lm, 5.18, -3.40, 0.45, col=(218, 72, 62))
# Entry bench + tiny boots + yellow backpack on SOUTH wall under W_S3 (clear of front door swing!)
lm.box((4.25, -7.76, 0.38), (5.65, -7.34, 0.43), PAINT, (218, 178, 126))
for lx in (4.32, 5.52):
    lm.box((lx, -7.72, 0.0), (lx + 0.06, -7.38, 0.38), PAINT, WHITE_TRIM)
boot_pair(lm, 4.55, -7.54, 0.0, col=(238, 196, 52))       # small kid's yellow rain boots
boot_pair(lm, 4.92, -7.54, 0.0, col=(68, 112, 162))       # blue sneakers
lm.box((5.25, -7.68, 0.43), (5.52, -7.44, 0.72), PAINT, (238, 188, 56))  # kid's yellow backpack
lm.box((5.28, -7.44, 0.46), (5.49, -7.41, 0.62), PAINT, (218, 92, 68))   # front pocket
# Coat hooks beside front door (west of front door, flush against south wall!)
lm.box((1.72, -7.83, 1.38), (2.40, -7.78, 1.50), PAINT, (182, 136, 88))
for hx in (1.84, 2.06, 2.28):
    lm.rod((hx, -7.78, 1.44), (hx, -7.72, 1.44), 0.015, STEEL, (186, 188, 192), sides=6)
hanging_coat(lm, 1.98, -7.77, 1.42, (208, 72, 64), length=0.46)
# Wooden family bookshelf on north wall left of TV — OPEN FRONT FACING SOUTH (-y) into the living room!
lm.box((2.40, -1.26, 0.0), (3.60, -1.20, 1.82), PAINT, (166, 120, 76), skip='Yz')       # back panel against wallpaper
lm.box((2.40, -1.54, 0.0), (2.45, -1.20, 1.82), PAINT, (182, 136, 88), skip='Yz')       # left side
lm.box((3.55, -1.54, 0.0), (3.60, -1.20, 1.82), PAINT, (182, 136, 88), skip='Yz')       # right side
lm.box((2.40, -1.54, 1.78), (3.60, -1.20, 1.83), PAINT, (182, 136, 88), skip='Y')       # top
for sz in (0.04, 0.44, 0.84, 1.24, 1.54):
    lm.box((2.44, -1.54, sz), (3.56, -1.24, sz + 0.03), PAINT, MAPLE_DARK, skip='Y')
book_cols = [(196, 68, 58), (64, 126, 178), (226, 182, 58), (78, 152, 92), (168, 96, 148), (236, 132, 62)]
for row_i, sz in enumerate((0.07, 0.47, 0.87, 1.27)):
    for bi in range(10):
        bx = 2.49 + bi * 0.10
        bh = 0.21 + ((bi + row_i) % 3) * 0.035
        lm.box((bx, -1.50, sz), (bx + 0.078, -1.28, sz + bh), PAINT, book_cols[(bi + row_i * 2) % len(book_cols)], skip='Yz')
# Welcome mat inside front door (flush on floor!)
lm.face([(DOOR_F_C - 0.50, -7.72, 0.006), (DOOR_F_C + 0.50, -7.72, 0.006),
         (DOOR_F_C + 0.50, -7.02, 0.006), (DOOR_F_C - 0.50, -7.02, 0.006)], (0, 0, 1), MAT_T, fit=True)
# Kids' drawings & family photo art on living room walls
art_card(lm, (4.90, -1.195, 1.56), (0, -1, 0), ART_FAMILY, 0.72, 0.72, frame_col=MAPLE_DARK)
art_card(lm, (6.355, -2.35, 1.48), (-1, 0, 0), ART_DINO, 0.52, 0.52, frame_col=MAPLE)
lm.solid((4.30, -3.77, 0.0), (5.46, -3.13, 0.45))     # coffee table solid
lm.solid((4.25, -7.76, 0.0), (5.65, -7.34, 0.43))     # entry bench solid
lm.solid((2.40, -1.54, 0.0), (3.60, -1.20, 1.83))     # bookshelf solid
lm.solid((4.50, -1.83, 0.64), (5.30, -1.27, 1.24))     # TV solid matching cj_tele_1 above stand
lm.make()

sets.picture(p, (6.37, -6.55, F), 180, image=pictures.state_map((-100, -1100), (1500, 100), (512, 384)),
             width=0.92, height=0.68, z=1.55, mount=0.03, frame=MAPLE_DARK)

# ---------------------------------------------------------------------------------------------------- 2. KITCHEN & DINING
# Exposed timber beam ceiling over the family kitchen & dining room
sets.ceiling(p, (X_W, Y_S), (X_E, WALL_K), H, style='beams', colour=(246, 240, 226), seed=2)
# Green retro family kitchen along solid west wall (x = -6.14, y = -4.15 .. -0.15)
sets.kitchen(p, (X_W, -2.15, F), 0, units=('fridge', 'sink', 'unit', 'cooker'), style='green',
             splash_colour=(236, 240, 224), wall_shelf=True, things=2, seed=3)

kd = sets.Set(p, 'kitchen dining details', (0, 0, F), 270, 11)
km = kd.mesh
# Kids' crayon drawings taped directly onto the fridge front + family wall!
art_card(km, (-5.12, -3.98, 1.42), (1, 0, 0), ART_DINO, 0.30, 0.30)
art_card(km, (-4.15, -0.075, 1.48), (0, -1, 0), ART_RULES, 0.72, 0.72, frame_col=MAPLE_DARK)
art_card(km, (-3.15, -0.075, 1.42), (0, -1, 0), ART_TRUCK, 0.50, 0.50)
art_card(km, (-2.55, -0.075, 1.44), (0, -1, 0), ART_FAMILY, 0.48, 0.48)

# Family oak dining table at (-1.45, -4.35), 1.56 x 0.92 m, 0.74 m high (smooth maple finish)
TX, TY = -1.45, -4.35
km.box((TX - 0.78, TY - 0.46, 0.70), (TX + 0.78, TY + 0.46, 0.745), PAINT, (216, 178, 126))
km.box((TX - 0.70, TY - 0.38, 0.65), (TX + 0.70, TY + 0.38, 0.70), PAINT, MAPLE_DARK)
for lx in (TX - 0.68, TX + 0.62):
    for ly in (TY - 0.36, TY + 0.30):
        km.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.65), PAINT, MAPLE_DARK)
# Colorful placemats + ceramic cereal bowls + fruit bowl + juice carton on table
for px, py, pcol in ((TX - 0.40, TY - 0.24, (218, 96, 76)), (TX + 0.38, TY - 0.24, (86, 152, 188)),
                     (TX - 0.40, TY + 0.24, (234, 194, 68)), (TX + 0.38, TY + 0.24, (116, 174, 112))):
    km.box((px - 0.16, py - 0.11, 0.745), (px + 0.16, py + 0.11, 0.750), PAINT, pcol)
    km.rod((px, py, 0.750), (px, py, 0.80), 0.055, PAINT, (248, 244, 236), sides=7, end_radius=0.088)
    km.rod((px, py, 0.794), (px, py, 0.802), 0.072, PAINT, (232, 202, 146), sides=7)
km.rod((TX, TY, 0.745), (TX, TY, 0.805), 0.095, PAINT, (246, 238, 218), sides=7, end_radius=0.145)
km.rod((TX - 0.04, TY - 0.02, 0.80), (TX - 0.04, TY - 0.02, 0.855), 0.036, PAINT, (206, 62, 52), sides=6)
km.rod((TX + 0.05, TY + 0.02, 0.80), (TX + 0.05, TY + 0.02, 0.865), 0.038, PAINT, (236, 186, 56), sides=6)
km.solid((TX - 0.78, TY - 0.46, 0.0), (TX + 0.78, TY + 0.46, 0.745))

# Wooden toddler HIGH CHAIR on the east end of the dining table (smooth maple wood, facing -x into table!)
HX, HY = TX + 1.04, TY
km.box((HX - 0.18, HY - 0.18, 0.56), (HX + 0.18, HY + 0.18, 0.60), PAINT, (218, 182, 130))
km.box((HX + 0.14, HY - 0.18, 0.60), (HX + 0.19, HY + 0.18, 0.98), PAINT, (218, 182, 130))  # smooth maple high back
km.box((HX - 0.28, HY - 0.20, 0.75), (HX - 0.02, HY + 0.20, 0.785), PAINT, (238, 206, 82))       # bright yellow tray
km.rod((HX - 0.14, HY + 0.06, 0.785), (HX - 0.14, HY + 0.06, 0.865), 0.032, PAINT, (72, 158, 218), sides=6)  # sippy cup
for lx in (HX - 0.17, HX + 0.14):
    for ly in (HY - 0.17, HY + 0.14):
        km.box((lx - 0.02, ly - 0.02, 0.0), (lx + 0.02, ly + 0.02, 0.56), PAINT, MAPLE_DARK)
km.box((HX - 0.17, HY - 0.16, 0.28), (HX - 0.13, HY + 0.16, 0.31), PAINT, MAPLE_DARK)            # footrest
km.solid((HX - 0.28, HY - 0.20, 0.0), (HX + 0.19, HY + 0.20, 0.98))

# Four dining chairs (2120 med_din_chair_4 has model front at -x; verified by seats.py!):
#   facing 180 -> -x points +y (north), facing 0 -> -x points -y (south)
prop(2120, TX - 0.40, TY - 0.78, 180)   # south side -> facing +y (north) into table
prop(2120, TX + 0.38, TY - 0.78, 180)   # south side -> facing +y (north) into table
prop(2120, TX - 0.40, TY + 0.78, 0)     # north side -> facing -y (south) into table
prop(2120, TX + 0.38, TY + 0.78, 0)     # north side -> facing -y (south) into table

# SW Sunny Play Nook (under W_S1 and W_W1, completely below window sills!)
km.face([(-5.85, -7.45, 0.006), (-3.35, -7.45, 0.006), (-3.35, -4.95, 0.006), (-5.85, -4.95, 0.006)],
        (0, 0, 1), RUG_PLAY, fit=True)
# Open wooden toy box against south wall under W_S1 (height 0.44 m << sill 0.737 m above F!)
km.box((-5.15, -7.76, 0.0), (-4.05, -7.24, 0.44), PAINT, (218, 180, 128))
km.box((-5.08, -7.69, 0.18), (-4.12, -7.31, 0.45), PAINT, (72, 136, 186))
# Toys sticking up out of toy box
km.box((-4.98, -7.62, 0.44), (-4.82, -7.46, 0.60), PAINT, (218, 72, 62))
km.box((-4.56, -7.60, 0.44), (-4.38, -7.44, 0.58), PAINT, (238, 196, 62))
km.rod((-4.28, -7.50, 0.48), (-4.28, -7.50, 0.64), 0.055, PAINT, (88, 174, 96), sides=8)
km.solid((-5.15, -7.76, 0.0), (-4.05, -7.24, 0.62))
# Red wooden toy truck & blocks on the play rug
toy_truck(km, -4.75, -6.15, 0.0, col=(68, 136, 212))
block_cluster(km, -4.25, -6.05, 0.0)
km.solid((-4.92, -6.26, 0.0), (-4.12, -5.92, 0.18))
kd.mesh.make()

# Storytime rocking chair in SW corner facing NE (+x, +y) into play nook (2096 front is -y -> facing 45!)
prop(2096, -5.45, -6.85, 45)

# ---------------------------------------------------------------------------------------------------- 3. COMPACT BATHROOM
# Bathroom: x = -6.14 .. -2.45 (width 3.69 m), y = 0.00 .. 3.65, narrow window W_W2 at y = 2.10 .. 2.96
# Place sets.bathroom along NORTH wall (y = 3.65 - 0.06 = 3.59), centered at x = -4.30, facing 270 (south)!
sets.bathroom(p, (-4.30, WALL_H - 0.06, F), 270, width=3.45, mirror='cabinet', basin=2523,
              tile_colour=(222, 238, 240), towel=(226, 152, 86), tub=True, seed=7)

bath_d = sets.Set(p, 'bath kids stool', (0, 0, F), 270, 12)
bm = bath_d.mesh
# Cute blue wooden kids' step stool right in front of the BASIN so small kids can reach the tap!
bm.box((-3.74, 2.72, 0.16), (-3.34, 2.96, 0.20), PAINT, (86, 156, 206))
bm.box((-3.74, 2.72, 0.0), (-3.68, 2.96, 0.16), PAINT, (86, 156, 206))
bm.box((-3.40, 2.72, 0.0), (-3.34, 2.96, 0.16), PAINT, (86, 156, 206))
bm.solid((-3.74, 2.72, 0.0), (-3.34, 2.96, 0.20))
bm.face([(-5.20, 1.85, 0.006), (-4.30, 1.85, 0.006), (-4.30, 2.55, 0.006), (-5.20, 2.55, 0.006)],
        (0, 0, 1), RUG_PLAY, fit=True)
bm.make()

# ---------------------------------------------------------------------------------------------------- 4. HALLWAY & LAUNDRY
# Washer on north wall of hallway facing SOUTH (facing=270 -> front -y points -y south!), clear of wall!
prop(2337, -1.78, 3.05, 270)
hall = sets.Set(p, 'hallway details', (0, 0, F), 270, 13)
hm = hall.mesh
# Wicker laundry basket beside washer filled with folded colorful towels
hm.box((-1.15, 3.12, 0.0), (-0.70, 3.52, 0.34), PAINT, (194, 156, 106))
hm.box((-1.10, 3.16, 0.34), (-0.75, 3.48, 0.41), PAINT, (242, 236, 224))
hm.box((-1.08, 3.19, 0.41), (-0.77, 3.45, 0.47), PAINT, (104, 166, 182))
hm.solid((-1.15, 3.12, 0.0), (-0.70, 3.52, 0.47))
# Small hallway side table with phone (south of W_E2, clear of window!)
hm.box((1.22, 0.14, 0.72), (1.58, 0.56, 0.76), PAINT, (214, 178, 128))
hm.box((1.25, 0.17, 0.0), (1.30, 0.22, 0.72), PAINT, MAPLE_DARK)
hm.box((1.50, 0.17, 0.0), (1.55, 0.22, 0.72), PAINT, MAPLE_DARK)
hm.box((1.25, 0.48, 0.0), (1.30, 0.53, 0.72), PAINT, MAPLE_DARK)
hm.box((1.50, 0.48, 0.0), (1.55, 0.53, 0.72), PAINT, MAPLE_DARK)
hm.solid((1.22, 0.14, 0.0), (1.58, 0.56, 0.76))
art_card(hm, (-2.375, 2.75, 1.48), (1, 0, 0), ART_FAMILY, 0.56, 0.56, frame_col=MAPLE_DARK)
hm.make()
sets.telephone(p, (1.40, 0.35, F + 0.76), 180, (226, 214, 184), seed=14)

# ---------------------------------------------------------------------------------------------------- 5. KIDS' BEDROOM & PLAYROOM
# x = -6.14 .. -0.45, y = 3.65 .. 8.84 (5.69 x 5.19 m), windows W_W3, W_N1, W_N2
kids = sets.Set(p, 'kids bedroom', (0, 0, F), 270, 15)
km2 = kids.mesh

# Bright striped play rug right in the middle
km2.face([(-4.65, 4.95, 0.006), (-1.85, 4.95, 0.006), (-1.85, 7.25, 0.006), (-4.65, 7.25, 0.006)],
         (0, 0, 1), RUG_PLAY, fit=True)

# Cozy wooden TWIN BED against south-west wall (smooth painted maple frame!)
km2.box((-6.08, 3.85, 0.18), (-4.20, 4.85, 0.34), PAINT, (212, 174, 122))     # frame
km2.box((-6.10, 3.83, 0.0), (-5.98, 4.87, 0.86), PAINT, (212, 174, 122))      # headboard
km2.box((-4.22, 3.83, 0.0), (-4.12, 4.87, 0.54), PAINT, (212, 174, 122))      # footboard
km2.box((-5.98, 3.89, 0.34), (-4.22, 4.81, 0.50), PAINT, (244, 240, 232))     # mattress
km2.box((-5.52, 3.88, 0.50), (-4.22, 4.82, 0.54), PAINT, (218, 88, 76))       # cheerful red quilt
km2.box((-5.52, 3.88, 0.54), (-5.28, 4.82, 0.555), PAINT, (248, 224, 108))    # folded yellow stripe
km2.box((-5.94, 4.02, 0.50), (-5.58, 4.68, 0.62), PAINT, (246, 246, 242))     # pillow
km2.solid((-6.10, 3.83, 0.0), (-4.12, 4.87, 0.54))
km2.solid((-6.10, 3.83, 0.54), (-5.98, 4.87, 0.86))

# Wooden TODDLER CRIB with matching slatted rails all around (symmetric so seats.py never mistakes it for a chair!)
km2.box((-5.90, 7.56, 0.24), (-4.52, 8.50, 0.38), PAINT, WHITE_TRIM)          # crib base
km2.box((-5.90, 7.58, 0.38), (-4.52, 8.48, 0.48), PAINT, (246, 246, 240))     # crib mattress
km2.box((-5.36, 7.60, 0.48), (-4.56, 8.46, 0.52), PAINT, (112, 184, 142))     # soft green blanket
for cx in (-5.90, -4.58):
    for cy in (7.56, 8.44):
        km2.box((cx, cy, 0.0), (cx + 0.06, cy + 0.06, 0.96), PAINT, WHITE_TRIM)
for side_x in (-5.885, -4.565):
    km2.box((side_x, 7.56, 0.92), (side_x + 0.03, 8.50, 0.97), PAINT, WHITE_TRIM)
    for sy in np.linspace(7.70, 8.36, 4):
        km2.box((side_x + 0.004, sy - 0.012, 0.38), (side_x + 0.026, sy + 0.012, 0.92), PAINT, WHITE_TRIM)
for side_y in (7.56, 8.44):
    km2.box((-5.90, side_y, 0.92), (-4.52, side_y + 0.05, 0.97), PAINT, WHITE_TRIM)
    for sx in np.linspace(-5.70, -4.72, 6):
        km2.box((sx - 0.012, side_y + 0.013, 0.38), (sx + 0.012, side_y + 0.037, 0.92), PAINT, WHITE_TRIM)
km2.solid((-5.90, 7.56, 0.0), (-4.52, 8.50, 0.52))
km2.solid((-5.90, 7.56, 0.52), (-4.52, 8.50, 0.97))

# Low KIDS' DRAWING TABLE + 2 tiny colorful stools right in front of the sunny north windows!
DTX, DTY = -2.45, 7.75
km2.box((DTX - 0.44, DTY - 0.30, 0.46), (DTX + 0.44, DTY + 0.30, 0.50), PAINT, (226, 190, 138))
for lx in (DTX - 0.40, DTX + 0.35):
    for ly in (DTY - 0.26, DTY + 0.21):
        km2.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.46), PAINT, WHITE_TRIM)
km2.box((DTX - 0.26, DTY - 0.14, 0.50), (DTX - 0.02, DTY + 0.08, 0.506), PAINT, (250, 246, 236))
km2.box((DTX + 0.06, DTY - 0.10, 0.50), (DTX + 0.28, DTY + 0.12, 0.506), PAINT, (250, 246, 236))
km2.rod((DTX + 0.30, DTY + 0.18, 0.50), (DTX + 0.30, DTY + 0.18, 0.58), 0.036, PAINT, (226, 86, 72), sides=6)
for sx, scol in ((DTX - 0.22, (218, 82, 68)), (DTX + 0.22, (72, 142, 206))):
    km2.rod((sx, DTY - 0.48, 0.26), (sx, DTY - 0.48, 0.30), 0.14, PAINT, scol, sides=8)
    km2.box((sx - 0.025, DTY - 0.505, 0.0), (sx + 0.025, DTY - 0.455, 0.26), PAINT, WHITE_TRIM)
km2.solid((DTX - 0.44, DTY - 0.30, 0.0), (DTX + 0.44, DTY + 0.30, 0.50))

# Kids' wooden toy shelf against south wall — OPEN FRONT FACING NORTH (+y) into the kids' room!
km2.box((-3.30, 3.74, 0.0), (-1.80, 3.79, 1.05), PAINT, (186, 142, 92))       # back against south wall
km2.box((-3.30, 3.74, 0.0), (-3.25, 4.08, 1.05), PAINT, (206, 162, 108))      # left side
km2.box((-1.85, 3.74, 0.0), (-1.80, 4.08, 1.05), PAINT, (206, 162, 108))      # right side
km2.box((-3.30, 3.74, 1.01), (-1.80, 4.08, 1.05), PAINT, (206, 162, 108))     # top
for sz in (0.04, 0.34, 0.68):
    km2.box((-3.26, 3.77, sz), (-1.84, 4.08, sz + 0.03), PAINT, MAPLE_DARK)
block_cluster(km2, -2.95, 3.92, 0.71)
toy_truck(km2, -2.25, 3.92, 0.71, col=(238, 192, 56))
for bi, col in enumerate(((218, 72, 62), (72, 142, 206), (86, 174, 96), (238, 196, 62), (178, 92, 152))):
    km2.box((-3.14 + bi * 0.14, 3.82, 0.37), (-3.04 + bi * 0.14, 4.02, 0.60), PAINT, col)
km2.solid((-3.30, 3.74, 0.0), (-1.80, 4.08, 1.05))

# Play rug block tower + toy truck
block_cluster(km2, -3.50, 6.05, 0.0)
toy_truck(km2, -2.75, 5.75, 0.0, col=(82, 168, 96))

# Framed crayon drawings lining kids' bedroom walls
art_card(km2, (-2.55, 3.725, 1.54), (0, 1, 0), ART_DINO, 0.68, 0.68, frame_col=(228, 188, 62))
art_card(km2, (-1.65, 3.725, 1.50), (0, 1, 0), ART_TRUCK, 0.56, 0.56, frame_col=(72, 142, 206))
art_card(km2, (-0.525, 4.65, 1.48), (-1, 0, 0), ART_FAMILY, 0.64, 0.64, frame_col=(218, 86, 72))
km2.make()

# ---------------------------------------------------------------------------------------------------- 6. BACK MUDROOM
# x = -0.45 .. 1.64, y = 3.65 .. 8.84 (back door DOOR_B at y = 4.85..5.74, window W_E3 at y = 6.29..8.17)
# Timber plank ceiling & vertical wood-board north wall for a cozy country mudroom
sets.ceiling(p, (WALL_M, WALL_H), (X_E, Y_N), H, style='boards', colour=(236, 220, 194), seed=3)
sets.wall_finish(p, ((WALL_M + 0.06 + X_E) / 2, Y_N, F), 270, X_E - (WALL_M + 0.06), height=H - F,
                 style='boards', upright=True, colour=(228, 206, 174), seed=2)

mud = sets.Set(p, 'back mudroom', (0, 0, F), 270, 16)
mm = mud.mesh
# Doormat inside back door
mm.face([(0.82, DOOR_B_C - 0.50, 0.006), (1.56, DOOR_B_C - 0.50, 0.006),
         (1.56, DOOR_B_C + 0.50, 0.006), (0.82, DOOR_B_C + 0.50, 0.006)], (0, 0, 1), MAT_T, fit=True)
# Mudroom bench + rain boots along NORTH wall (nudged south of wood-board cladding!)
mm.box((-0.10, 8.38, 0.40), (1.35, 8.78, 0.45), PAINT, (216, 178, 126))
for lx in (-0.04, 1.28):
    mm.box((lx, 8.42, 0.0), (lx + 0.06, 8.74, 0.40), PAINT, WHITE_TRIM)
boot_pair(mm, 0.25, 8.56, 0.0, col=(238, 196, 52))
boot_pair(mm, 0.65, 8.56, 0.0, col=(218, 76, 68))
boot_pair(mm, 1.05, 8.56, 0.0, col=(64, 96, 72))
# Coat hooks above mudroom bench with sleeved jackets!
mm.box((0.0, 8.76, 1.42), (1.25, 8.81, 1.54), PAINT, (182, 136, 88))
for hx in (0.20, 0.62, 1.04):
    mm.rod((hx, 8.76, 1.48), (hx, 8.70, 1.48), 0.015, STEEL, (186, 188, 192), sides=6)
hanging_coat(mm, 0.20, 8.74, 1.44, (68, 136, 198), length=0.50)   # blue rain jacket
hanging_coat(mm, 0.62, 8.74, 1.44, (238, 194, 58), length=0.42)   # kid's yellow slicker
# Red wooden kid's pull WAGON parked neatly on the EAST wall south of back door (loaded with tall stacked toy blocks, leaves full 1.35 m clear aisle through ARCH_MUD!)
mm.box((1.00, 3.88, 0.16), (1.56, 4.46, 0.32), PAINT, (208, 62, 54))
mm.box((1.05, 3.93, 0.20), (1.51, 4.41, 0.34), PAINT, (158, 42, 36))
mm.box((1.08, 3.96, 0.32), (1.32, 4.20, 0.52), PAINT, (238, 196, 62))
mm.box((1.28, 4.18, 0.32), (1.48, 4.38, 0.50), PAINT, (72, 146, 212))
mm.box((1.14, 4.02, 0.52), (1.30, 4.18, 0.68), PAINT, (88, 174, 96))
for wx in (1.06, 1.50):
    for wy in (3.85, 4.49):
        mm.rod((wx, wy - 0.015, 0.10), (wx, wy + 0.015, 0.10), 0.10, PAINT, (42, 42, 46), sides=6)
mm.box((1.26, 4.46, 0.20), (1.30, 4.78, 0.23), PAINT, (186, 188, 192))
mm.box((1.18, 4.76, 0.20), (1.38, 4.80, 0.23), PAINT, (48, 48, 52))
mm.solid((-0.10, 8.38, 0.0), (1.35, 8.78, 0.45))
mm.solid((1.00, 3.88, 0.0), (1.56, 4.46, 0.52))
mm.solid((1.14, 4.02, 0.52), (1.30, 4.18, 0.68))
mm.make()

# Varied ceiling lamps: opal globes in living/kitchen/kids' room, flush frosted domes in bath/hall/mudroom
sets.ceiling_lamps(p, (4.00, -4.50, F), 270, H - F, rows=1, columns=1, style='globe', colour=(255, 240, 206), seed=1)
sets.ceiling_lamps(p, (-2.60, -4.80, F), 270, H - F, rows=1, columns=2, spacing=(3.2, 2.0), style='globe', colour=(255, 242, 210), seed=3)
sets.ceiling_lamps(p, (-4.30, 1.85, F), 270, H - F, rows=1, columns=1, style='dome', colour=(244, 248, 255), seed=4)
sets.ceiling_lamps(p, (-0.40, 1.85, F), 270, H - F, rows=1, columns=1, style='dome', colour=(255, 242, 212), seed=5)
sets.ceiling_lamps(p, (-3.25, 6.25, F), 270, H - F, rows=1, columns=1, style='globe', colour=(255, 242, 212), seed=6)
sets.ceiling_lamps(p, (0.60, 6.30, F), 270, H - F, rows=1, columns=1, style='dome', colour=(255, 242, 212), seed=7)

# Small indoor houseplants in sunny corners (clear of kitchen & doors!)
prop(2253, 5.95, -7.45, 0)
prop(2253, -0.35, -7.45, 0)

# ---------------------------------------------------------------------------------------------------- people (2 parents, life.Home)
# The game has no children; the two parents live here with a full daily routine:
#   Mom (199, CWFYFR2) and Dad (161, CWMYFR) come and go through the front door.
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X_W, Y_S, 0.0), *local(X_FE, Y_N, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.FamilyDillimore]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

h = life.Home(p)
for name, x, y, z in (
    ('street', DOOR_F_C, -13.0, -0.11),
    ('step_low', DOOR_F_C, -12.25, 0.10),
    ('step_mid', DOOR_F_C, -11.75, 0.40),
    ('porch', DOOR_F_C, -9.2, F),
    ('front_in', DOOR_F_C, -6.9, F),
    ('liv_sw', 2.30, -5.80, F),
    ('liv_w', 2.00, -3.50, F),
    ('liv_nw', 2.35, -2.35, F),
    ('liv_n', 4.10, -2.35, F),
    ('liv_ne', 5.85, -2.45, F),
    ('liv_e', 5.85, -4.15, F),
    ('arch_liv', 1.64, -5.30, F),
    ('din_se', 0.65, -5.85, F),
    ('din_s', -1.45, -6.05, F),
    ('din_sw_c', -3.10, -6.05, F),
    ('din_sw', -3.10, -4.35, F),
    ('play_n', -4.25, -5.35, F),
    ('din_e', 0.55, -2.85, F),
    ('din_n', -1.45, -2.65, F),
    ('kitchen', -4.50, -2.60, F),
    ('kitchen_cook', -4.55, -0.80, F),
    ('arch_hall', -0.65, -0.70, F),
    ('hall_s', -0.65, 1.35, F),
    ('laundry', -1.78, 2.00, F),
    ('hall_n', 0.55, 2.45, F),
    ('mudroom', 0.55, 4.90, F),
    ('mud_n', 0.55, 7.60, F),
    ('kids_e', 0.15, 6.80, F),
    ('kids_w', -1.15, 6.80, F),
    ('kids_c', -2.45, 6.20, F),
):
    h.point(name, x, y, z)
h.link('street', 'step_low', 'step_mid', 'porch', 'front_in', 'liv_sw', 'liv_w', 'liv_nw', 'liv_n', 'liv_ne', 'liv_e')
h.link('liv_sw', 'arch_liv', 'din_se', 'din_s', 'din_sw_c', 'din_sw', 'kitchen', 'kitchen_cook')
h.link('din_sw_c', 'play_n')
h.link('din_se', 'din_e', 'din_n', 'kitchen')
h.link('din_e', 'arch_hall', 'hall_s', 'laundry')
h.link('hall_s', 'hall_n', 'mudroom', 'mud_n')
h.link('mudroom', 'kids_e', 'kids_w', 'kids_c')

h.spot('sofa', 'liv_e', (4.90, -5.05), (0, 1), 'sit', F, up=0.09)
h.spot('armchair', 'liv_n', (2.95, -3.45), (1, 0), 'at_table', F, up=0.12)
h.spot('rocker', 'play_n', (-5.45, -6.85), (1, 1), 'sit', F, up=0.09)
h.spot('table_prep', 'din_sw', (-2.68, -4.35), (1, 0), 'stand', F)
h.spot('table_look', 'din_sw', (-2.68, -4.35), (1, 0), 'look', F)
h.spot('kitchen_sink', 'kitchen', (-4.80, -2.85), (-1, 0), 'wash', F)
h.spot('kitchen_cook', 'kitchen_cook', (-4.80, -0.75), (-1, 0), 'stand', F)
h.spot('laundry', 'laundry', (-1.78, 2.22), (0, 1), 'stand', F)
h.spot('kids_look', 'kids_c', (-3.25, 6.20), (-1, 0), 'look', F)
h.spot('mudroom', 'mud_n', (0.55, 7.95), (0, 1), 'stand', F)

h.away(15.0, -11.5, -0.57)
h.away(14.0, -16.0, -0.82)

# Mom (199): morning kitchen -> breakfast prep -> school/errands -> laundry -> kids' room -> dinner prep -> reading -> rocker -> dishes -> bed
h.person(199, 'woman', {6: 'kitchen_sink', 7: 'table_prep', 8: 'out', 12: 'laundry', 15: 'kids_look',
                        17: 'kitchen_cook', 18: 'armchair', 19: 'rocker', 20: 'kitchen_sink', 21: 'out'})
# Dad (161): morning coffee -> reading -> work -> mudroom -> sofa -> table -> kids' room -> evening TV -> bed
h.person(161, 'man', {6: 'kitchen_cook', 7: 'armchair', 8: 'out', 16: 'mudroom', 17: 'sofa',
                      18: 'table_look', 19: 'kids_look', 20: 'sofa', 22: 'out'})

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(DOOR_F_C, -11.5, 0.7)
p.opening((DOOR_F[0], OUT_S, F), (DOOR_F[1], Y_S, DOOR_F[2]), axis=1)
p.opening((X_E, DOOR_B[0], F), (OUT_E, DOOR_B[1], DOOR_B[2]), axis=0)
for a, b in WIN_SOUTH:
    p.opening((a, OUT_S, SILL), (b, Y_S, HEAD), axis=1)
for a, b in WIN_EAST_F:
    p.opening((X_FE, a, SILL), (OUT_FE, b, HEAD), axis=0)
for a, b in WIN_EAST_M:
    p.opening((X_E, a, SILL), (OUT_E, b, HEAD), axis=0)
for a, b in WIN_NORTH:
    p.opening((a, Y_N, SILL), (b, OUT_N, HEAD), axis=1)
for a, b in WIN_WEST:
    p.opening((OUT_W, a, SILL), (X_W, b, HEAD), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (DOOR_F_C, -6.7),
    'living center': (3.75, -3.50),
    'arch to dining': (1.64, -3.80),
    'dining table': (TX, TY - 1.35),
    'kitchen counter': (-4.20, -2.05),
    'play nook': (-3.65, -6.10),
    'hallway south': (-0.75, 0.85),
    'bathroom door': (-2.45, 1.30),
    'bathroom center': (-4.25, 1.60),
    'hallway north': (0.55, 2.75),
    'mudroom center': (0.60, 5.30),
    'back deck': (2.95, 5.30),
    'kids door': (-0.45, 6.80),
    'kids play rug': (-2.45, 6.20),
    'kids drawing table': (-2.45, 6.75),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_F_C, -6.5, F + 1.55), (3.90, -2.30, F + 1.55), (2.20, -4.10, F + 1.55),
    (-0.20, -4.00, F + 1.55), (-3.80, -3.20, F + 1.55), (-4.00, -5.80, F + 1.55),
    (-0.75, 1.60, F + 1.55), (-3.80, 1.40, F + 1.55), (0.60, 5.30, F + 1.55),
    (0.60, 7.20, F + 1.55), (-2.20, 6.20, F + 1.55), (-4.60, 6.20, F + 1.55),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((3.2, -21.5, 2.8), (1.0, -7.8, 1.8), (1280, 800), 60)
    front.save(os.path.join(folder, 'front.png'))
    above = look((0.2, 0.4, 24.5), (0.2, 0.45, 0.0), (1280, 800), 52, cut=B.position[2] + 3.05)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((2.20, -7.15, F + 1.55), (5.05, -2.40, F + 1.00), (1280, 800), 80)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((1.40, -5.50, F + 1.58), (-4.40, -1.70, F + 1.05), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    kids_pic = look((-0.85, 6.95, F + 1.55), (-5.20, 5.65, F + 0.85), (1280, 800), 80)
    kids_pic.save(os.path.join(folder, 'kids_room.png'))
    mud_pic = look((0.60, 4.10, F + 1.55), (0.60, 8.20, F + 0.90), (1280, 800), 76)
    mud_pic.save(os.path.join(folder, 'mudroom.png'))
    bath_pic = look((-2.75, 1.25, F + 1.55), (-4.70, 3.30, F + 1.05), (1280, 800), 80)
    bath_pic.save(os.path.join(folder, 'bathroom.png'))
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
