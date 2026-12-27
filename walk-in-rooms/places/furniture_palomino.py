"""Palomino Discount Furniture in Palomino Creek: sw_furnistore01 at (2309, 56).

A cheerful 1992 small-town discount furniture showroom matching the big exterior sign
("Discount FURNITURE - Turning Trailers into HOMES") and red/yellow/blue street bunting.

Layout (inside x = -4.78..+3.82, y = -12.24..+12.24, ceiling 3.40 m):
- West storefront: both giant painted windows (sw_storewin01, 9.13 m each) are real clear glass with 4-bay
  aluminium mullions looking straight into the showroom wings; the recessed double glass entrance door
  (sw_door12) uses double swinging shop_narrow doors with an ENTRANCE transom.
- Center: straight clear front-to-back promenade from the street double door to the rear loading alley
  double steel doors (bow_abbmetaldoor -> double steel doors), flanked by the oak sales/checkout counter
  on the south side and a concrete receiving apron with shipping crates on the north side.
- South wing: Living room vignette (sofa, armchair, coffee table, retro TV, floor lamp, burgundy woven rug),
  "Trailer Special" vintage couch vignette with rocking chair & one small joke sign, and a Bedroom vignette
  (double bed, nightstands, dresser, wardrobe, teal woven rug).
- North wing: Dining room vignette (wood dining table with 4 chairs), dark-plum lounge vignette (sofa,
  coffee table, patterned armchair, navy woven rug), upright rolled-rug display rack, and a Home Office
  corner (executive desk, swivel chair, bookshelf).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import cut
import dff
import pictures
import scene
import sets
import txd
from place import Place

p = Place('FurniturePalomino', 'sw_furnistore01', (2309, 56), 101500, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of sw_furnistore01 (aligned with world axes, Angle = 0.0):
# Exterior flat ground (both west parking lot and east loading alley) sits at z = 0.008.
F, H = 0.05, 3.40                  # 4.2 cm over the pavement (0.008); 3.35 m showroom ceiling
X0, X1 = -4.78, 3.82               # inner faces of west and east walls (8.60 m deep)
Y0, Y1 = -12.24, 12.24             # inner faces of south and north walls (24.48 m wide)

# Front vestibule recess matches sw_furnistore01 brick piers (y = -1.461..+1.461, recessed to x = -4.492)
VEST_Y0, VEST_Y1 = -1.461, 1.461
X_DOOR_W = -4.391                  # painted sw_door12 plane
X0_VEST = -4.30                    # inner face of front vestibule wall

# Back loading door (bow_abbmetaldoor)
X_DOOR_E = 3.906                   # painted bow_abbmetaldoor plane

# Painted door & window bounds measured directly from sw_furnistore01
WIN_SILL, WIN_HEAD = 0.672, 2.969
WIN_SOUTH = (-11.742, -2.609)
WIN_NORTH = (2.609, 11.742)
WIN_PANE_X = -4.891

DOOR_W_RAW = (-1.172, 1.180, 2.375)
DOOR_E_RAW = (-1.016, 1.023, 2.367)

# Double 0.95 x 2.10 m swinging leaves centered at y = 0 (2 cm gap at center, so zero leaf clash!)
DOOR_HALF_GAP = 0.96
DOOR_OPEN_Z = F + 2.10

# ---------------------------------------------------------------------------------------------------- textures
p.texture('ah_yelplnks', like=('contachou1_lae2', 'ah_yelplnks'))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='arialbd', stripe=None):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if stripe:
        d.rectangle((0, 0, w, int(h * 0.16)), fill=stripe)
        d.rectangle((0, int(h * 0.84), w, h), fill=stripe)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 32))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


CREAM = (242, 236, 222)
INK = (36, 32, 30)
NAVY = (34, 54, 88)                # echoes blue/red/yellow bunting outside
RED = (158, 42, 38)
GOLD = (224, 178, 56)
TEAL = (64, 118, 122)
OAK_DARK = (108, 74, 46)
ALU = (146, 150, 154)
STEEL_DARK = (74, 78, 84)
WOOD = sets.WOOD
STEEL = sets.STEEL

# 1. Showroom terrazzo/linoleum tile (warm cream & oatmeal flecks, NOT dark or dirty)
rng = np.random.RandomState(21)
fl = Image.new('RGB', (128, 128), (222, 212, 194))
df = ImageDraw.Draw(fl)
for gx in (0, 64):
    for gy in (0, 64):
        shade = 0 if (gx == gy) else -6
        df.rectangle((gx, gy, gx + 63, gy + 63), fill=(222 + shade, 212 + shade, 194 + shade))
for g in (0, 63, 64, 127):
    df.line((0, g, 127, g), fill=(184, 174, 158))
    df.line((g, 0, g, 127), fill=(184, 174, 158))
for _ in range(90):
    px, py = int(rng.randint(2, 126)), int(rng.randint(2, 126))
    c = [(192, 180, 162), (236, 228, 214), (168, 156, 140)][int(rng.randint(0, 3))]
    df.rectangle((px, py, px + 1, py + 1), fill=c)
FLOOR_T = p.texture('df_floor', fl, plain=True)

# 2. Loading-bay smooth grey concrete apron
conc = np.random.RandomState(22).normal(168, 7, (64, 64, 1)).repeat(3, 2)
CONC_T = p.texture('df_concrete', Image.fromarray(np.clip(conc, 0, 255).astype(np.uint8)), plain=True)

# 3. Warm showroom drywall
wall_arr = np.random.RandomState(23).normal(240, 2.5, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('df_wall', Image.fromarray(np.clip(wall_arr, 0, 255).astype(np.uint8)), plain=True)

# 4. Honey-oak plank wainscot & counter wood
rng_o = np.random.RandomState(24)
oak_arr = np.zeros((128, 128, 3), dtype=float)
oak_arr[:, :] = (176, 130, 84)
for x in range(0, 128, 16):
    oak_arr[:, x:x + 16] += rng_o.uniform(-10, 10)
    oak_arr[:, x:x + 1] -= 34
oak_arr += rng_o.normal(0, 3.5, (128, 128, 1))
OAK_T = p.texture('df_oak', Image.fromarray(np.clip(oak_arr, 0, 255).astype(np.uint8)), plain=True)

# 5. Welcome mat (crisp dark charcoal ribbed carpet)
mat = Image.new('RGB', (64, 64), (58, 62, 68))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(38, 42, 46))
MAT_T = p.texture('df_mat', mat, plain=True)

# 6. Three distinct woven retail showroom rugs (clean bright patterns — ZERO dirt look!)
def make_rug(name, base, border, accent, style='medallion'):
    img = Image.new('RGB', (256, 256), base)
    d = ImageDraw.Draw(img)
    d.rectangle((10, 10, 245, 245), outline=border, width=14)
    d.rectangle((28, 28, 227, 227), outline=accent, width=4)
    if style == 'medallion':
        d.polygon([(128, 56), (196, 128), (128, 200), (60, 128)], fill=border, outline=accent)
        d.polygon([(128, 86), (166, 128), (128, 170), (90, 128)], fill=CREAM, outline=accent)
        d.ellipse((112, 112, 144, 144), fill=accent)
    elif style == 'border':
        for k in (54, 78):
            d.rectangle((k, k, 255 - k, 255 - k), outline=accent, width=3)
        d.rectangle((96, 96, 160, 160), fill=border, outline=accent, width=3)
    else:  # stripes
        for y in range(44, 212, 24):
            d.rectangle((36, y, 220, y + 10), fill=accent if (y // 24) % 2 else border)
    # Subtle woven thread texture
    arr = np.asarray(img, float)
    arr[::2, :, :] *= 0.96
    arr += np.random.RandomState(hash(name) % 999).normal(0, 3, (256, 256, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)))


RUG_BURG = make_rug('df_rug_burg', (134, 48, 50), (226, 214, 190), (212, 168, 72), 'medallion')
RUG_NAVY = make_rug('df_rug_navy', (42, 64, 102), (224, 216, 196), (212, 172, 68), 'border')
RUG_TEAL = make_rug('df_rug_teal', (68, 122, 126), (232, 226, 212), (212, 182, 134), 'stripes')

# 7. Crisp signs & transom panels (powers of two for TXD)
sign('df_transom_in', (512, 128), (48, 54, 62), [(0.5, 'ENTRANCE', .58, CREAM)], border=GOLD, face='arialbd')
sign('df_logo', (512, 256), CREAM, [
    (0.24, 'DISCOUNT', .22, RED),
    (0.54, 'FURNITURE', .36, INK),
    (0.82, 'Turning Trailers into HOMES  -  Palomino Creek', .11, NAVY),
], border=RED, face='georgiab')
sign('df_living', (512, 128), NAVY, [(0.5, 'LIVING ROOM SETS', .46, CREAM)], border=GOLD, face='arialbd')
sign('df_bedroom', (512, 128), TEAL, [(0.5, 'BEDROOM SPECIALS', .46, CREAM)], border=CREAM, face='arialbd')
sign('df_dining', (512, 128), NAVY, [(0.5, 'DINING & HOME OFFICE', .44, CREAM)], border=GOLD, face='arialbd')
sign('df_clear', (512, 128), RED, [(0.5, 'CLEARANCE  -  ALL SALES FINAL', .40, CREAM)], border=GOLD, face='arialbd')
sign('df_credit', (512, 128), CREAM, [
    (0.32, 'EASY CREDIT', .28, RED),
    (0.68, 'ASK EARL  -  LOCAL DELIVERY', .18, NAVY),
], border=NAVY, face='arialbd')
sign('df_hours', (256, 256), CREAM, [
    (0.18, 'STORE HOURS', .17, NAVY),
    (0.39, 'Mon - Sat  9 - 6', .11, INK),
    (0.54, 'Sunday  11 - 4', .11, INK),
    (0.73, 'Free loading out back', .09, RED),
    (0.86, 'Cash, check & terms', .09, NAVY),
], border=NAVY, face='arialbd')
sign('df_special', (512, 256), CREAM, [
    (0.22, 'TRAILER SPECIAL', .20, RED),
    (0.52, '$199', .36, INK),
    (0.80, 'Fits Thru Most Doors!', .13, NAVY),
], border=RED, face='arialbd')
sign('df_loading', (512, 128), (222, 180, 52), [(0.5, 'LOADING ALLEY  -  EMPLOYEES ONLY', .38, INK)], border=INK, face='arialbd')

# August 1992 calendar (matches era!)
cal = Image.new('RGB', (256, 256), CREAM)
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 72), fill=NAVY)
dc.text((128, 28), 'PALOMINO CREEK', font=font(20, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 54), 'AUGUST 1992', font=font(18, 'arialbd'), fill=GOLD, anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=RED if i == 0 else NAVY, anchor='mm')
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
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=RED, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=OAK_DARK, width=4)
CAL_T = p.texture('df_calendar', cal)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    bands = ((F, 1.02, OAK_T, 1.2, (234, 218, 196)), (1.02, H, PAINT, 1.0, (246, 242, 232)))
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
    # Dado rail at 1.02 m, navy-slate skirting board, and cream cornice
    for z0, z1, col, thick in ((1.00, 1.06, OAK_DARK, 0.025), (F, F + 0.11, NAVY, 0.02), (H - 0.08, H, (226, 220, 208), 0.025)):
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


# Main showroom floor (plus recessed vestibule floor & concrete loading-bay apron)
flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 1.0)
flat(X0_VEST - 0.22, VEST_Y0, X0, VEST_Y1, F, True, FLOOR_T, 1.0)       # through front door threshold
flat(X1, DOOR_E_RAW[0], X_DOOR_E + 0.08, DOOR_E_RAW[1], F, True, FLOOR_T, 1.0)  # through back door threshold
# Smooth concrete loading apron right inside the back alley door (north & back-east receiving bay)
flat(1.85, -1.85, X1, 4.95, F + 0.003, True, CONC_T, 1.2)
m.box((1.82, -1.88, F + 0.002), (1.89, 4.95, F + 0.007), PAINT, GOLD)
m.box((1.82, -1.88, F + 0.002), (X1, -1.81, F + 0.007), PAINT, GOLD)
m.box((1.82, 4.90, F + 0.002), (X1, 4.97, F + 0.007), PAINT, GOLD)

# Ceiling
flat(X0, Y0, X1, Y1, H, False, 'ah_yelplnks', 1.6, light=1.18)

# Solid floor slab underneath room + vestibule
m.solid((X0 - 0.20, Y0, F - 0.14), (X1 + 0.18, Y1, F))

# West storefront walls (south & north of recessed vestibule)
west_south_holes = [(WIN_SOUTH[0], WIN_SOUTH[1], WIN_SILL, WIN_HEAD)]
west_north_holes = [(WIN_NORTH[0], WIN_NORTH[1], WIN_SILL, WIN_HEAD)]
wall(0, X0, Y0, VEST_Y0, 1, west_south_holes)
wall(0, X0, VEST_Y1, Y1, 1, west_north_holes)
solid_wall(0, X0, Y0, VEST_Y0, -1, west_south_holes)
solid_wall(0, X0, VEST_Y1, Y1, -1, west_north_holes)

# Recessed entrance vestibule interior walls (full height F..H, wraps neatly behind sw_furnistore01 brick piers)
door_w_holes = [(-0.92, 0.92, F, F + 2.06)]
wall(0, X0_VEST, VEST_Y0, VEST_Y1, 1, door_w_holes)
wall(1, VEST_Y0, X0, X0_VEST, -1)       # faces SOUTH (-y) into south showroom wing
wall(1, VEST_Y1, X0, X0_VEST, 1)        # faces NORTH (+y) into north showroom wing
solid_wall(0, X0_VEST, VEST_Y0, VEST_Y1, -1, door_w_holes)
solid_wall(1, VEST_Y0, X0, X0_VEST, 1)
solid_wall(1, VEST_Y1, X0, X0_VEST, -1)
# Solid top cap sealing the vestibule box from z = H up inside the wall
flat(X0, VEST_Y0, X0_VEST, VEST_Y1, H, True, PAINT, 1.0, light=1.0, colour=(232, 226, 214))

# East back wall with double loading door (hole matches p.opening so closed-wall flood seals cleanly)
door_e_holes = [(-0.92, 0.92, F, F + 2.06)]
wall(0, X1, Y0, Y1, -1, door_e_holes)
solid_wall(0, X1, Y0, Y1, 1, door_e_holes)

# South & north party walls (windowless shared walls)
wall(1, Y0, X0, X1, 1)
wall(1, Y1, X0, X1, -1)
solid_wall(1, Y0, X0, X1, -1)
solid_wall(1, Y1, X0, X1, 1)

m.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_store_window(a0, a1):
    # Outer aluminium frame (1 cm inside brick reveal to avoid coplanar z-fighting)
    def bar(y0, y1, z0, z1, deep=0.035, col=ALU):
        frames.mesh.box((WIN_PANE_X - deep, y0, z0), (WIN_PANE_X + deep, y1, z1), STEEL, col)
    bar(a0, a1, WIN_SILL + 0.008, WIN_SILL + 0.060)
    bar(a0, a1, WIN_HEAD - 0.060, WIN_HEAD - 0.008)
    bar(a0 + 0.008, a0 + 0.060, WIN_SILL + 0.008, WIN_HEAD - 0.008)
    bar(a1 - 0.060, a1 - 0.008, WIN_SILL + 0.008, WIN_HEAD - 0.008)
    # 3 slim vertical mullions (4 equal tall display bays matching sw_storewin01!)
    for i in (1, 2, 3):
        ym = a0 + (a1 - a0) * i / 4.0
        bar(ym - 0.028, ym + 0.028, WIN_SILL + 0.060, WIN_HEAD - 0.060, deep=0.028)
    # Clear glass pane + solid collision
    q = [(WIN_PANE_X, a0, WIN_SILL), (WIN_PANE_X, a1, WIN_SILL),
         (WIN_PANE_X, a1, WIN_HEAD), (WIN_PANE_X, a0, WIN_HEAD)]
    glass.mesh.face(q, (1, 0, 0), 'a51_glass', (214, 224, 232),
                    uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((WIN_PANE_X - 0.02, a0, WIN_SILL), (WIN_PANE_X + 0.02, a1, WIN_HEAD))
# Watertight reveal liners sealing top & sides from WIN_PANE_X to inner wall X0 (no sky slits from any angle!)
    # Kept 1.5 cm clear of cut.frame outer planes to prevent coplanar z-fighting.
    frames.mesh.box((-4.88, a0 - 0.05, WIN_HEAD + 0.018), (X0 + 0.015, a1 + 0.05, WIN_HEAD + 0.15), PAINT, (238, 234, 226))
    frames.mesh.box((WIN_PANE_X + 0.015, a0 - 0.06, WIN_SILL + 0.008), (X0 + 0.015, a0 + 0.004, WIN_HEAD - 0.008), PAINT, (232, 226, 214))
    frames.mesh.box((WIN_PANE_X + 0.015, a1 - 0.004, WIN_SILL + 0.008), (X0 + 0.015, a1 + 0.06, WIN_HEAD - 0.008), PAINT, (232, 226, 214))
    # Interior warm oak windowsill ledge (sits 1 cm above brick sill to avoid coplanar flicker)
    frames.mesh.box((WIN_PANE_X + 0.015, a0 - 0.04, WIN_SILL + 0.010), (X0 + 0.06, a1 + 0.04, WIN_SILL + 0.044), OAK_T, (224, 200, 166))


build_store_window(*WIN_SOUTH)
build_store_window(*WIN_NORTH)

# West entrance double door frame + ENTRANCE transom matching sw_door12 (flush watertight surround wrapping into piers)
frames.mesh.box((X_DOOR_W - 0.09, DOOR_W_RAW[0] - 0.06, -0.02), (X0_VEST + 0.02, -DOOR_HALF_GAP, DOOR_W_RAW[2] + 0.06), STEEL, ALU, solid=True)
frames.mesh.box((X_DOOR_W - 0.09, DOOR_HALF_GAP, -0.02), (X0_VEST + 0.02, DOOR_W_RAW[1] + 0.06, DOOR_W_RAW[2] + 0.06), STEEL, ALU, solid=True)
frames.mesh.box((X_DOOR_W - 0.09, -DOOR_HALF_GAP, DOOR_OPEN_Z), (X0_VEST + 0.02, DOOR_HALF_GAP, DOOR_W_RAW[2] + 0.06),
                PAINT, (255, 255, 255), faces={'x': dict(texture='df_transom_in', colour=(255, 255, 255), fit=True)}, solid=True)
# Extra threshold slab closing the bottom of the front door reveal
frames.mesh.box((X_DOOR_W - 0.12, -DOOR_HALF_GAP - 0.08, -0.03), (X0_VEST + 0.03, DOOR_HALF_GAP + 0.08, F), STEEL, ALU)

# East loading alley double steel door frame + dark louver transom matching bow_abbmetaldoor (wrapping into brick reveal)
frames.mesh.box((X1 - 0.02, DOOR_E_RAW[0] - 0.06, -0.02), (X_DOOR_E + 0.09, -DOOR_HALF_GAP, DOOR_E_RAW[2] + 0.06), STEEL, STEEL_DARK, solid=True)
frames.mesh.box((X1 - 0.02, DOOR_HALF_GAP, -0.02), (X_DOOR_E + 0.09, DOOR_E_RAW[1] + 0.06, DOOR_E_RAW[2] + 0.06), STEEL, STEEL_DARK, solid=True)
frames.mesh.box((X1 - 0.02, -DOOR_HALF_GAP, DOOR_OPEN_Z), (X_DOOR_E + 0.09, DOOR_HALF_GAP, DOOR_E_RAW[2] + 0.06), STEEL, (54, 58, 62), solid=True)
# Extra threshold slab closing the bottom of the back door reveal
frames.mesh.box((X1 - 0.03, -DOOR_HALF_GAP - 0.08, -0.03), (X_DOOR_E + 0.12, DOOR_HALF_GAP + 0.08, F), STEEL, STEEL_DARK)

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging double doors (2 cm center gap, hinges 1.92 m apart > 2 * 0.95 m, zero clash!)
w_door_s = p.door('shop_narrow', (X_DOOR_W, -DOOR_HALF_GAP, F), 90)
w_door_n = p.door('shop_narrow', (X_DOOR_W, DOOR_HALF_GAP, F), 270)
e_door_s = p.door('steel', (X_DOOR_E, -DOOR_HALF_GAP, F), 90)
e_door_n = p.door('steel', (X_DOOR_E, DOOR_HALF_GAP, F), 270)

# ---------------------------------------------------------------------------------------------------- cut sw_furnistore01
parts = []
vis_holes = [
    ((-4.90, WIN_SOUTH[0], WIN_SILL), (X0 + 0.01, WIN_SOUTH[1], WIN_HEAD - 0.005)),
    ((-4.90, WIN_NORTH[0], WIN_SILL), (X0 + 0.01, WIN_NORTH[1], WIN_HEAD - 0.005)),
    ((X_DOOR_W - 0.14, DOOR_W_RAW[0], 0.002), (X0_VEST + 0.02, DOOR_W_RAW[1], DOOR_W_RAW[2])),
    ((X1 - 0.02, DOOR_E_RAW[0], 0.002), (X_DOOR_E + 0.14, DOOR_E_RAW[1], DOOR_E_RAW[2])),
]
col_holes = [
    ((-4.90, WIN_SOUTH[0], WIN_SILL), (X0 + 0.01, WIN_SOUTH[1], WIN_HEAD - 0.005)),
    ((-4.90, WIN_NORTH[0], WIN_SILL), (X0 + 0.01, WIN_NORTH[1], WIN_HEAD - 0.005)),
    ((X_DOOR_W - 0.18, DOOR_W_RAW[0], -0.02), (X0_VEST + 0.02, DOOR_W_RAW[1], DOOR_W_RAW[2] + 0.01)),
    ((X1 - 0.02, DOOR_E_RAW[0], -0.02), (X_DOOR_E + 0.18, DOOR_E_RAW[1], DOOR_E_RAW[2] + 0.01)),
]
# Cut room in 3 clean boxes so the exterior front vestibule piers & ceiling stay 100% intact!
ROOMS = [
    ((X0 - 0.02, Y0 - 0.02, 0.015), (X1 + 0.02, VEST_Y0, 3.85)),
    ((X0 - 0.02, VEST_Y1, 0.015), (X1 + 0.02, Y1 + 0.02, 3.85)),
    ((X0_VEST - 0.02, VEST_Y0 - 0.01, 0.015), (X1 + 0.02, VEST_Y1 + 0.01, 3.85)),
]
for q in B.parts:
    for rlo, rhi in ROOMS:
        q = cut.part(q, rlo, rhi, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Brick reveal jambs inside the storefront windows and doorways
parts.append(cut.frame((WIN_PANE_X, WIN_SOUTH[0], WIN_SILL), (X0, WIN_SOUTH[1], WIN_HEAD), 0, 'sw_brick03', uv=0.25))
parts.append(cut.frame((WIN_PANE_X, WIN_NORTH[0], WIN_SILL), (X0, WIN_NORTH[1], WIN_HEAD), 0, 'sw_brick03', uv=0.25))
parts.append(cut.frame((X_DOOR_W, DOOR_W_RAW[0], -0.01), (X0_VEST, DOOR_W_RAW[1], DOOR_W_RAW[2]), 0, 'sw_brick03', uv=0.25))
parts.append(cut.frame((X1, DOOR_E_RAW[0], -0.01), (X_DOOR_E, DOOR_E_RAW[1], DOOR_E_RAW[2]), 0, 'sw_brick03', uv=0.25))

solid = B.collision
for rlo, rhi in ROOMS:
    solid = cut.collision(solid, rlo, rhi, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building
# Remove occluder right inside sw_furnistore01 so the game never hides the showroom!
p.map_lines.append('NoOccluder=2306.65, 56.3957, 25.1914')

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, cx, cy, facing, z=F, collide=True, spin=0):
    """Place a GTA furniture model with its footprint centered at (cx, cy) and its base flush on z.
    Set.game() already centers the model footprint and aligns its lowest point to z."""
    s = sets.Set(p, 'item %d %.1f %.1f' % (number, cx, cy), (cx, cy, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def table_lamp(cx, cy, z, shade_col=(244, 232, 204), base_col=(156, 124, 72)):
    ls = sets.Set(p, 'table lamp', (cx, cy, z), 0, 70)
    lm = ls.mesh
    lm.rod((0, 0, 0.0), (0, 0, 0.03), 0.09, STEEL, base_col, sides=10)
    lm.rod((0, 0, 0.03), (0, 0, 0.30), 0.035, STEEL, base_col, sides=8, end_radius=0.022)
    lm.rod((0, 0, 0.28), (0, 0, 0.48), 0.16, PAINT, shade_col, sides=12, end_radius=0.10)
    lm.solid((-0.14, -0.14, 0.0), (0.14, 0.14, 0.48))
    lm.make()


def floor_lamp(cx, cy, shade_col=(244, 232, 204), base_col=(164, 134, 78)):
    ls = sets.Set(p, 'floor lamp', (cx, cy, F), 0, 71)
    lm = ls.mesh
    lm.rod((0, 0, 0.0), (0, 0, 0.035), 0.15, STEEL, base_col, sides=10)
    lm.rod((0, 0, 0.035), (0, 0, 1.48), 0.020, STEEL, base_col, sides=8)
    lm.rod((0, 0, 1.38), (0, 0, 1.72), 0.24, PAINT, shade_col, sides=12, end_radius=0.16)
    lm.solid((-0.15, -0.15, 0), (0.15, 0.15, 1.72))
    ls.occupies((-0.15, -0.15, 0), (0.15, 0.15, 1.75))
    lm.make()


def rug(x0, y0, x1, y1, texture, name):
    rs = sets.Set(p, 'rug ' + name, (0, 0, 0), 270, 80)
    rs.mesh.face([(x0, y0, F + 0.006), (x1, y0, F + 0.006), (x1, y1, F + 0.006), (x0, y1, F + 0.006)],
                 (0, 0, 1), texture, fit=True)
    rs.mesh.make()


def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 16)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.02, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# ---------------------------------------------------------------------------------------------------- showroom rugs & welcome mat
rug(-4.48, -7.85, -1.55, -3.55, RUG_BURG, 'south_living')
rug(0.55, -11.35, 3.65, -7.25, RUG_TEAL, 'south_bedroom')
rug(-4.48, 7.65, -1.55, 11.75, RUG_NAVY, 'north_lounge')

mat_s = sets.Set(p, 'welcome_mat', (0, 0, 0), 270, 81)
mat_s.mesh.face([(-4.18, -1.02, F + 0.005), (-2.88, -1.02, F + 0.005),
                 (-2.88, 1.02, F + 0.005), (-4.18, 1.02, F + 0.005)],
                (0, 0, 1), MAT_T, fit=True)
mat_s.mesh.make()

# ---------------------------------------------------------------------------------------------------- sales / checkout counter (south-east of lobby)
# Counter runs N-S along x = 1.65, y = -5.15..-2.55, customer front faces WEST (-x, facing = 180)
# Wait: Set facing=180 puts local -y toward -x (west/customer), +y toward +x (east/clerk), +x south, -x north.
CTR_X, CTR_Y = 1.45, -3.85
cs = sets.Set(p, 'sales counter', (CTR_X, CTR_Y, F), 180, 30)
cm = cs.mesh
cm.box((-1.30, -0.35, 0.0), (1.30, 0.35, 0.88), OAK_T, (216, 186, 146))
cm.box((-1.30, -0.365, 0.0), (1.30, -0.345, 0.11), PAINT, NAVY)
for u in (-0.82, 0.0, 0.82):
    cm.box((u - 0.34, -0.37, 0.17), (u + 0.34, -0.345, 0.80), OAK_T, (186, 146, 102))
cm.box((-1.35, -0.39, 0.88), (1.35, 0.39, 0.935), OAK_T, (236, 214, 178))
# Service bell + neat stack of price catalogs / invoice pads
cm.rod((0.46, -0.18, 0.935), (0.46, -0.18, 0.99), 0.05, STEEL, (214, 178, 86), sides=10)
cm.rod((0.46, -0.18, 0.99), (0.46, -0.18, 1.005), 0.015, STEEL, (226, 192, 98), sides=8)
for i in range(3):
    cm.box((-1.02 + i * 0.02, -0.18, 0.935 + i * 0.022), (-0.72 + i * 0.02, 0.08, 0.955 + i * 0.022),
           PAINT, (CREAM if i % 2 else (206, 214, 224)))
cm.solid((-1.34, -0.38, 0), (1.34, 0.38, 0.935))
cs.occupies((-1.34, -0.38, 0), (1.34, 0.38, 1.25))
cs.mesh.make()

# Till (2369 keys at +y -> facing 180 turns +y to +x EAST, straight toward clerk!)
prop(2369, CTR_X - 0.02, CTR_Y + 0.58, 180, z=F + 0.935, collide=False)
# Desk telephone facing the clerk
sets.telephone(p, (CTR_X + 0.14, CTR_Y - 0.36, F + 0.935), 0, (64, 68, 74), seed=31)
# Matching wooden sideboard behind the clerk (drawers on +y -> facing 180 puts drawers WEST toward clerk!)
prop(2020, X1 - 0.34, CTR_Y + 0.18, 180)

# ---------------------------------------------------------------------------------------------------- SOUTH WING: Living Room, Trailer Special & Bedroom
# Living Room Vignette A (clearly visible through south storefront window!)
prop(1702, -3.02, -7.15, 90)           # brown wood-trim sofa facing NORTH (+y) toward coffee table & TV
prop(1705, -4.22, -5.60, 0)            # matching armchair facing EAST (+x) toward coffee table
prop(1814, -2.55, -5.60, 90)           # coffee table between sofa and TV (clear of armchair)
prop(2313, -3.02, -4.15, 270)          # wooden TV table facing SOUTH (-y) toward sofa
prop(1786, -3.02, -4.15, 270, z=F + 0.50, collide=False)  # CRT TV facing SOUTH (-y) toward sofa
floor_lamp(-4.36, -7.48)               # slim warm brass floor lamp beside sofa corner (zero clash!)

# Small decor books + mug on coffee table
_b = sets.Set(p, 'coffee_table_items', (-2.55, -5.60, F + 0.50), 270, 40)
_b.mesh.box((-0.26, -0.14, 0.0), (0.04, 0.10, 0.028), PAINT, NAVY)
_b.mesh.box((-0.22, -0.10, 0.028), (0.06, 0.12, 0.052), PAINT, RED)
_b.mesh.make()
sets.cup(p, (-2.28, -5.58, F + 0.50), 0, CREAM, mug=True, seed=41)

# Vignette B: "Trailer Special" vintage couch corner (south-west)
prop(1712, -3.88, -10.55, 0)           # vintage brown couch facing EAST (+x), clear of west wall
prop(2331, -3.88, -8.88, 0)            # small side table
table_lamp(-3.88, -8.88, F + 0.67)     # warm brass table lamp (zero glow leak!)
prop(1735, -1.95, -11.40, 90)          # floral wingback armchair facing NORTH (+y) into room (>1.5 m clear!)
prop(2096, -1.85, -8.90, 180)          # wooden rocking chair facing WEST (-x) toward side table/window

# One small joke sign on a wooden easel beside the $199 Trailer Special couch!
easel = sets.Set(p, 'trailer special easel', (-2.25, -10.15, F), 45, 45)
em = easel.mesh
em.box((-0.22, -0.02, 0.0), (-0.18, 0.02, 0.96), OAK_T, (186, 146, 102))
em.box((0.18, -0.02, 0.0), (0.22, 0.02, 0.96), OAK_T, (186, 146, 102))
em.box((-0.20, 0.0, 0.48), (0.20, 0.03, 0.52), OAK_T, (186, 146, 102))
em.box((-0.02, 0.02, 0.0), (0.02, 0.30, 0.04), OAK_T, (166, 128, 88))
em.rod((0.0, 0.28, 0.02), (0.0, 0.02, 0.88), 0.018, OAK_T, (166, 128, 88), sides=6)
em.box((-0.34, -0.045, 0.52), (0.34, -0.01, 0.86), PAINT, CREAM,
       faces={'y': dict(texture='df_special', colour=(255, 255, 255), fit=True)})
em.solid((-0.34, -0.06, 0), (0.34, 0.30, 0.96))
easel.occupies((-0.34, -0.06, 0), (0.34, 0.30, 0.96))
em.make()

# Vignette C: Bedroom Set (south-east corner, zero windows blocked)
prop(1745, 2.38, -9.20, 180)           # double bed headboard against EAST wall, facing WEST (-x)
prop(2021, 3.46, -10.85, 180)          # south nightstand
prop(2021, 3.46, -7.55, 180)           # north nightstand
table_lamp(3.46, -10.85, F + 0.90)     # bedside lamp (zero glow leak!)
prop(2020, 0.95, Y0 + 0.34, 90)        # matching wooden dresser along south wall facing NORTH (+y), clear of nightstand
prop(2025, 3.24, -6.08, 180)           # tall oak wardrobe clear of both nightstand and sideboard

# ---------------------------------------------------------------------------------------------------- NORTH WING: Dining, Lounge, Rug Rack & Home Office
# Dining Room Vignette A (clearly visible through north storefront window!)
DIN_X, DIN_Y = -2.85, 5.45
prop(2115, DIN_X, DIN_Y, 90)           # solid wood dining table (E-W: 1.98 x 0.98 m)
# 4 dining chairs (1720 rest_chair, front is -y -> facing 90 = NORTH, 270 = SOUTH), clear of table edges!
prop(1720, DIN_X - 0.50, DIN_Y - 0.88, 90)
prop(1720, DIN_X + 0.50, DIN_Y - 0.88, 90)
prop(1720, DIN_X - 0.50, DIN_Y + 0.88, 270)
prop(1720, DIN_X + 0.50, DIN_Y + 0.88, 270)
# Table centerpiece bowl
_dt = sets.Set(p, 'dining_bowl', (DIN_X, DIN_Y, F + 0.79), 0, 48)
_dt.mesh.vessel((0, 0, 0), 0.11, 0.15, 0.015, 0.06, CREAM, (186, 68, 56))
_dt.mesh.make()

# Lounge Vignette B (north-west corner, visible through north window!)
prop(1706, -3.02, 11.45, 270)          # plum sofa against north wall facing SOUTH (-y)
prop(1819, -3.02, 9.75, 0)             # round coffee table
prop(1755, -4.18, 9.75, 0)             # retro patterned armchair facing EAST (+x)
floor_lamp(-1.55, 11.50)               # tall brass floor lamp beside sofa (zero clash, zero glow leak!)

# Tall wooden bookshelf + cabinet on north wall (windowless, 10 cm clear of wall!)
prop(1742, -0.55, Y1 - 0.30, 270)      # bookshelf facing SOUTH (-y)
prop(2328, 0.65, Y1 - 0.48, 270)       # small oak chest facing SOUTH (-y)
table_lamp(0.65, Y1 - 0.48, F + 0.75)  # warm table lamp (zero glow leak!)

# Home Office Vignette C (north-east corner: desk kneehole faces WEST into open showroom, chair faces EAST into kneehole!)
prop(2205, 2.15, 9.65, 180)            # executive dark-wood desk kneehole facing WEST (-x)
prop(1806, 1.05, 9.65, 180)            # office chair (front +y -> facing 180 = EAST into desk kneehole!)
prop(2330, 2.75, Y1 - 0.46, 270)       # matching tall office cabinet/wardrobe along north wall facing SOUTH (-y)

# Upright Rolled Carpet & Rug Display Rack (east wall, north of loading bay!)
rack = sets.Set(p, 'rug display rack', (X1, 6.75, F), 180, 60)
rm = rack.mesh
# Frame: along local x = -1.25..+1.25, depth from wall y = +0.0..+0.55 -> Wait: Set facing=180 puts +y EAST (wall), -y WEST (room)
rm.box((-1.25, -0.52, 0.0), (1.25, -0.02, 0.14), OAK_T, (172, 132, 88))
rm.box((-1.25, -0.10, 0.14), (-1.15, -0.02, 1.98), OAK_T, (162, 122, 80))
rm.box((1.15, -0.10, 0.14), (1.25, -0.02, 1.98), OAK_T, (162, 122, 80))
rm.box((-1.25, -0.44, 1.62), (1.25, -0.38, 1.68), STEEL, (192, 162, 84))  # brass retaining bar
rug_cols = [RED, NAVY, TEAL, (214, 182, 118), (118, 66, 98)]
for i, rc in enumerate(rug_cols):
    rx = -0.92 + i * 0.46
    rm.rod((rx, -0.27, 0.14), (rx, -0.20, 1.88), 0.145, PAINT, rc, sides=10)
    rm.rod((rx, -0.20, 1.86), (rx, -0.20, 1.90), 0.075, PAINT, (72, 62, 54), sides=8)  # rolled hollow core
rm.solid((-1.25, -0.52, 0), (1.25, 0, 1.98))
rack.occupies((-1.25, -0.52, 0), (1.25, 0, 2.02))
rm.make()

# ---------------------------------------------------------------------------------------------------- Receiving / Shipping corner (east wall north of loading door)
prop(2912, 3.25, 2.45, 0)              # upright wooden shipping crate
prop(2912, 3.25, 2.45, 14, z=F + 0.70, collide=False)  # stacked crate cleanly on top
prop(1438, 2.48, 4.15, 90)             # cardboard box pile pulled well clear of east wall & crates
# Entry leafy potted plants flanking the front vestibule (well clear of door swings!)
prop(2253, -4.18, -2.02, 0)
prop(2253, -4.18, 2.02, 180)
# Showroom plant near the dining/window pier
prop(2253, -4.25, 3.25, 0)

# ---------------------------------------------------------------------------------------------------- signs, delivery map, calendar & ceiling lamps
hang(X1 - 0.005, -3.85, 2.65, 180, 'df_logo', 2.20, 0.82, 'logo')
hang(X1 - 0.005, -3.85, 1.82, 180, 'df_credit', 1.48, 0.42, 'credit')
hang(-2.85, Y0 + 0.005, 2.68, 90, 'df_living', 2.10, 0.46, 'living')
hang(2.15, Y0 + 0.005, 2.68, 90, 'df_bedroom', 2.00, 0.44, 'bedroom')
hang(-2.55, Y1 - 0.005, 2.68, 270, 'df_dining', 2.15, 0.47, 'dining')
hang(2.15, Y1 - 0.005, 2.68, 270, 'df_clear', 2.10, 0.46, 'clearance')
hang(X1 - 0.005, 0.0, 2.72, 180, 'df_loading', 1.88, 0.41, 'loading')
hang(X1 - 0.005, -1.65, 1.72, 180, 'df_hours', 0.50, 0.50, 'hours')
hang(X1 - 0.005, 2.10, 1.72, 180, CAL_T, 0.56, 0.56, 'calendar')
# State delivery zone map behind the showroom counter!
sets.picture(p, (X1, -6.20, F), 180, image=pictures.state_map((1600, -400), (2600, 600), (512, 384)),
             width=1.18, height=0.88, z=1.82, mount=0.04, frame=OAK_DARK)

# Recessed-style fluorescent showroom ceiling panels (2 columns x 5 rows evenly across the big showroom)
sets.ceiling_lamps(p, (-0.48, 0.0, F), 270, H - F, rows=5, columns=2, spacing=(4.2, 4.6),
                   style='panel', colour=(255, 248, 232))

# ---------------------------------------------------------------------------------------------------- people (4 locals: Earl + mover + 2 shoppers)
CLERK = (2.35, -3.85)
PAY = (0.52, -3.85)
# Exits sit tucked around the north & south brick corner walls, out of sight of BOTH storefront windows!
# Added waypoint nodes along the sidewalk so customers walk straight past the front wall corners cleanly.
NODES = [
    (-8.20, 0.0),      # 1: parking lot outside front double door (clears telgrphpole02!)
    (-2.60, 0.0),      # 2: lobby entrance just inside welcome mat
    (-0.45, 0.0),      # 3: main promenade junction
    (-0.45, -3.85),    # 4: promenade outside checkout counter
    (0.52, -3.85),     # 5: checkout pay spot
    (-0.45, 5.45),     # 6: north dining vignette stop
    (-0.45, -6.20),    # 7: south living room vignette stop
    (1.45, 0.0),       # 8: rear loading aisle stop
]
LINKS = '1-2,2-3,3-4,4-5,3-6,3-7,3-8'
# Exits sit past the north & south brick corner walls, out of sight of ALL indoor nodes and clear of telgrphpole02!
EXITS = [(-6.00, -19.50), (-6.00, 19.50)]
SPOTS = [(5, 270), (6, 90), (7, 90), (8, 270)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, -0.4), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.FurniturePalomino]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.FurniturePalomino]
Center=%s
Radius=50
PickRadius=35
Max=2
Interval=25,50
Clerk=158, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=5, %.0f
''' % (box, ANGLE % 360, node(-0.45, 0.0), *local(*CLERK, F + 1.0), turn(90), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(270))

# 3 static showroom locals (GTA SA ped headings: 0=+y N, 90=-x W, 180=-y S, 270=+x E)
CROWD = [
    (196, (-3.02, -6.95), 0, 'PED, SEAT_idle'),                 # testing living room sofa, facing north (+y) toward TV!
    (198, (-1.15, 5.45), 90, 'COP_AMBIENT, Copbrowse_loop'),    # admiring dining room set, facing west (-x)
    (161, (1.55, 2.55), 270, 'COP_AMBIENT, Coplook_think'),     # checking shipping crates, facing east (+x)
]
p.ini += '\n[Crowd.FurniturePalomino]\nRadius=50\nCenter=%s\n' % node(-0.45, 0.0) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(-6.60, 0.0, 0.4)
# Clear opening overlaps each 0.95 x 2.10 leaf by 4 cm on left, right, and top; depth encloses the 5 cm leaf!
p.opening((X_DOOR_W - 0.06, -0.92, F), (X0_VEST, 0.92, F + 2.06), axis=0)
p.opening((X1 - 0.04, -0.92, F), (X_DOOR_E + 0.06, 0.92, F + 2.06), axis=0)
p.opening((WIN_PANE_X - 0.04, WIN_SOUTH[0], WIN_SILL), (X0 + 0.02, WIN_SOUTH[1], WIN_HEAD), axis=0)
p.opening((WIN_PANE_X - 0.04, WIN_NORTH[0], WIN_SILL), (X0 + 0.02, WIN_NORTH[1], WIN_HEAD), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (-2.60, 0.0),
    'rear loading door inside': (2.25, 0.0),
    'checkout counter': PAY,
    'behind counter': CLERK,
    'living room sofa': (-1.15, -5.80),
    'trailer special couch': (-1.45, -10.30),
    'bedroom set': (0.10, -9.20),
    'dining set': (-1.15, 5.45),
    'north lounge': (-1.25, 9.75),
    'rug rack': (2.40, 6.75),
    'home office desk': (0.35, 9.65),
    'receiving crates': (1.55, 2.55),
}.items()}

EYES = [local(*q) for q in (
    (-2.60, 0.0, 1.65), (1.80, 0.0, 1.65), (-0.45, 0.0, 1.65),
    (-0.45, -4.5, 1.65), (-0.45, -9.5, 1.65), (0.85, -8.8, 1.65),
    (2.60, -3.85, 1.65), (-0.45, 4.5, 1.65), (-0.45, 9.5, 1.65),
    (1.60, 7.2, 1.65), (1.20, 9.5, 1.65), (1.60, 2.8, 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-22.5, 0.0, 2.4), (-5.0, 0.0, 2.2), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-0.45, 0.0, 32.0), (-0.45, 0.01, 0.0), (1280, 800), 50, cut=B.position[2] + 3.05)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-2.75, 1.65, 1.68), (0.45, -7.80, 1.05), (1280, 800), 80)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-2.75, -1.65, 1.68), (0.45, 7.80, 1.05), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    back = look((15.5, 0.0, 2.5), (4.0, 0.0, 1.8), (1280, 800), 62)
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
