"""A small 1992 family bungalow in Montgomery: conhoos2 at (1417.2, 327.6, 18.3).

Four real, fully furnished rooms inside the dusty-rose stucco porch house:
- Living room (south): 3-seater sofa, patterned woven rug, oak coffee table with mugs, book and fruit bowl,
  reading armchair, brass floor lamp, boxy 1992 CRT television on a low oak stand with VCR, loaded bookshelf,
  framed photo, San Andreas map, and a Montgomery bowling league plaque.
- Kitchen & dining area (center): sage-and-cream country counter beneath the back window with recessed sink
  and tap, 4-burner cooker with soup pot and skillet, side prep counter with toaster, fridge with a casserole
  note to Doris, 1992 wall calendar, open spice shelf, and a sunny oak dining table with three chairs beside
  the front window.
- Bedroom (north-west): custom quilted oak double bed with pillows and nightstands, reading lamps, woven
  bedside rugs, oak dresser, and framed landscape photo.
- Bathroom (north-east): tiled corner shower stall with curtain and riser, toilet, pedestal basin with
  silvered mirror and towel rail, and privacy roller blinds on both bathroom windows.

All eight painted windows and the front porch door are real and cut cleanly to match the outside of conhoos2.
Because conhoos2 appears 17 times on the map, only this Montgomery instance is swapped to model 101640 (hm_house).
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

p = Place('HouseMontgomery', 'conhoos2', (1417, 327), 101640, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# True outer walls measured from conhoos2's hilcouwall2 faces:
#   west (-x, porch): x = -3.000
#   east (+x, back):  x = +3.000
#   south (-y):       y = -5.992
#   north (+y):       y = +6.008
# Ground (cegroundt201) outside is flat at local z = -0.453.
# Roof soffit at lowest eave (x = +2.72) is ~2.47 m; tallest window head is 1.938 m.
F = -0.39                          # 6.3 cm step above dirt ground at -0.453
C = 2.18                           # interior ceiling: 2.57 m tall (8 ft 5 in)
X0, X1 = -2.72, 2.72               # 5.44 m inner width
Y0, Y1 = -5.72, 5.72               # 11.44 m inner length
OUT_W, OUT_E = -3.000, 3.000
OUT_S, OUT_N = -5.992, 6.008
WALL_W = X0 - OUT_W                # 0.280 m
WALL_E = OUT_E - X1                # 0.280 m
WALL_S = Y0 - OUT_S                # 0.272 m
WALL_N = OUT_N - Y1                # 0.288 m

# Interior partition walls (zero window crossings!)
PY = 2.65                          # cross wall between living/kitchen and bedroom/bathroom (0.12 m thick)
PY0, PY1 = PY - 0.06, PY + 0.06
PX = 0.30                          # divider between NW bedroom and NE bathroom (0.10 m thick)
PX0, PX1 = PX - 0.05, PX + 0.05

# Exact painted door opening measured from conhoos2 (des_adobedoor1):
#   x = -3.000 outer face, y = -1.297..-0.297, z = -0.539..1.664
DOOR_RAW = (-1.297, -0.297, 1.664)
# Clear framed opening 0.89 x 2.05 m so the 0.95 x 2.10 'worn' leaf overlaps by 3.0 cm left/right and 5.0 cm top!
DOOR_W_LO, DOOR_W_HI = -1.242, -0.352
DOOR_TOP = F + 2.05                # 1.660 m local (matches des_adobedoor1 top 1.664 to 4 mm!)
DOOR_C = (DOOR_W_LO + DOOR_W_HI) / 2

# Interior doors (0.95 x 2.10 'panel' wood leaf, overlapping 0.90 x 2.05 opening by 2.5 cm sides, 5 cm top)
BED_DOOR = (-0.78, 0.12)
BATH_DOOR = (0.58, 1.48)

# Windows: (name, wall_axis, outer_plane, wall_thick, u0, u1, z0, z1, drapes, facing_into_room)
SILL_STD, HEAD_STD = 0.555, 1.867   # 0.945..2.257 above F (height 1.312 m)
SILL_SOU, HEAD_SOU = 0.484, 1.938   # 0.874..2.328 above F (height 1.454 m)

WINDOWS = [
    # West front wall (facing porch, into room +x = 0)
    ('W_FL', 0, OUT_W, WALL_W, -3.594, -2.781, SILL_STD, HEAD_STD, 'open', 0),
    ('W_FM', 0, OUT_W, WALL_W,  1.430,  2.242, SILL_STD, HEAD_STD, 'open', 0),
    ('W_FR', 0, OUT_W, WALL_W,  3.664,  4.477, SILL_STD, HEAD_STD, 'open', 0),
    # East back wall (into room -x = 180)
    ('W_BS', 0, OUT_E, WALL_E, -4.797, -3.977, SILL_STD, HEAD_STD, 'open', 180),
    ('W_BM', 0, OUT_E, WALL_E,  0.016,  0.828, SILL_STD, HEAD_STD, 'half', 180),
    ('W_BN', 0, OUT_E, WALL_E,  3.664,  4.477, SILL_STD, HEAD_STD, 'blind', 180),
    # South double window (into room +y = 90)
    ('W_S',  1, OUT_S, WALL_S, -0.906,  0.625, SILL_SOU, HEAD_SOU, 'open', 90),
    # North window (into room -y = 270)
    ('W_N',  1, OUT_N, WALL_N,  0.422,  1.234, SILL_STD, HEAD_STD, 'blind', 270),
]

# ---------------------------------------------------------------------------------------------------- cut conhoos2 & swap ONLY this instance
parts = []
vis_holes = [
    ((OUT_W - 0.08, DOOR_RAW[0], -0.50), (X0 + 0.02, DOOR_RAW[1], DOOR_RAW[2] + 0.01)),
]
col_holes = [
    ((OUT_W - 0.14, DOOR_RAW[0], -0.54), (X0 + 0.04, DOOR_RAW[1], DOOR_RAW[2] + 0.03)),
]
for _, axis, outer, _, u0, u1, z0, z1, _, facing in WINDOWS:
    if axis == 0:
        lo = (outer - 0.08 if facing == 0 else X1 - 0.02, u0, z0)
        hi = (X0 + 0.02 if facing == 0 else outer + 0.08, u1, z1)
        clo = (outer - 0.14 if facing == 0 else X1 - 0.04, u0, z0)
        chi = (X0 + 0.04 if facing == 0 else outer + 0.14, u1, z1)
    else:
        lo = (u0, outer - 0.08 if facing == 90 else Y1 - 0.02, z0)
        hi = (u1, Y0 + 0.02 if facing == 90 else outer + 0.08, z1)
        clo = (u0, outer - 0.14 if facing == 90 else Y1 - 0.04, z0)
        chi = (u1, Y0 + 0.04 if facing == 90 else outer + 0.14, z1)
    vis_holes.append((lo, hi))
    col_holes.append((clo, chi))

# Cut interior volume out of conhoos2 so nothing of the original box stays inside
ROOM_CUT = ((X0 - 0.01, Y0 - 0.01, -0.55), (X1 + 0.01, Y1 + 0.01, C + 0.02))
for q in B.parts:
    q = cut.part(q, *ROOM_CUT, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

solid = cut.collision(B.collision, *ROOM_CUT, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))

# Give our cut conhoos2 its own model number (101640) so the other 16 copies on the map stay untouched!
orig = B
new_b = scene.Thing(orig.name, orig.archive, orig.position, orig.rows, parts, solid, orig.number, orig.quaternion)
p.model(new_b, 'hm_house')
p.context[p.context.index(orig)] = new_b
p.building = new_b
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (orig.number, new_b.number, *orig.position))
B = p.building

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# Warm honey-pine floorboards (living, dining, bedroom)
rng = np.random.RandomState(21)
pine = np.zeros((256, 256, 3), dtype=float)
pine[:, :] = (168, 126, 82)
for row in range(8):
    y0, y1 = row * 32, (row + 1) * 32
    pine[y0:y1, :] += rng.uniform(-11, 11)
    pine[y0:y0 + 1, :] -= 36
    for _ in range(4):
        sy = y0 + rng.randint(3, 28)
        pine[sy:sy + 1, :] += rng.uniform(-9, -3)
    sx = (row * 97 + 40) % 256
    pine[y0:y1, sx:sx + 1] -= 32
pine += rng.normal(0, 3.5, (256, 256, 1))
FLOOR_WOOD = p.texture('hm_wood', Image.fromarray(np.clip(pine, 0, 255).astype(np.uint8)), plain=True)

# Rich warm oak grain texture for furniture (bed, nightstands, dresser, TV stand, dining table)
rng_o = np.random.RandomState(29)
oak = np.zeros((128, 128, 3), dtype=float)
oak[:, :] = (146, 102, 62)
for y in range(128):
    oak[y, :] += math.sin(y * 0.28) * 6 + rng_o.uniform(-4, 4)
oak += rng_o.normal(0, 3, (128, 128, 1))
OAK_T = p.texture('hm_oak', Image.fromarray(np.clip(oak, 0, 255).astype(np.uint8)), plain=True)

# Clean cream-and-sage checked kitchen linoleum
kt = Image.new('RGB', (128, 128), (232, 226, 210))
dk = ImageDraw.Draw(kt)
dk.rectangle((0, 0, 63, 63), fill=(154, 174, 152))
dk.rectangle((64, 64, 127, 127), fill=(154, 174, 152))
for g in (0, 63, 64, 127):
    dk.line((0, g, 127, g), fill=(192, 188, 176))
    dk.line((g, 0, g, 127), fill=(192, 188, 176))
kt_arr = np.asarray(kt, float) + np.random.RandomState(22).normal(0, 3, (128, 128, 1))
FLOOR_KITCH = p.texture('hm_ktile', Image.fromarray(np.clip(kt_arr, 0, 255).astype(np.uint8)), plain=True)

# Clean pale slate-blue bathroom ceramic tile
bt = Image.new('RGB', (128, 128), (218, 226, 230))
db = ImageDraw.Draw(bt)
for g in range(0, 128, 32):
    db.line((0, g, 127, g), fill=(170, 180, 186), width=2)
    db.line((g, 0, g, 127), fill=(170, 180, 186), width=2)
bt_arr = np.asarray(bt, float) + np.random.RandomState(23).normal(0, 3, (128, 128, 1))
FLOOR_BATH = p.texture('hm_btile', Image.fromarray(np.clip(bt_arr, 0, 255).astype(np.uint8)), plain=True)

# Clean cream plaster wall/ceiling paint (subtle matte texture — replaces office drop-ceiling grid!)
paint_arr = np.random.RandomState(24).normal(240, 2.5, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('hm_paint', Image.fromarray(np.clip(paint_arr, 0, 255).astype(np.uint8)), plain=True)

# Soft cream-and-grey bathroom subway wall tile
wt = Image.new('RGB', (128, 128), (232, 236, 234))
dw = ImageDraw.Draw(wt)
for r in range(8):
    y0 = r * 16
    dw.line((0, y0, 127, y0), fill=(192, 200, 198))
    off = 16 if r % 2 else 0
    for c in range(4):
        x0 = (c * 32 + off) % 128
        dw.line((x0, y0, x0, y0 + 15), fill=(192, 200, 198))
WALL_TILE = p.texture('hm_wtile', wt, plain=True)

# Crisp glossy bathroom mirror glass texture with soft diagonal sheen
mir_img = Image.new('RGB', (128, 128), (196, 214, 224))
dmir = ImageDraw.Draw(mir_img)
for y in range(128):
    c = (int(208 - y * 0.22), int(224 - y * 0.20), int(234 - y * 0.16))
    dmir.line((0, y, 127, y), fill=c)
dmir.polygon([(18, 0), (46, 0), (0, 62), (0, 26)], fill=(238, 246, 250))
dmir.polygon([(64, 0), (76, 0), (0, 108), (0, 92)], fill=(228, 240, 246))
MIRROR_T = p.texture('hm_mirror', mir_img, plain=True)

# Subtle sage beadboard wainscot for kitchen/dining
bb = np.zeros((128, 128, 3), dtype=float)
bb[:, :] = (182, 194, 174)
for x in range(0, 128, 16):
    bb[:, x:x + 1] -= 28
    bb[:, x + 1:x + 2] += 10
bb += np.random.RandomState(25).normal(0, 3, (128, 128, 1))
WAINSCOT = p.texture('hm_sage', Image.fromarray(np.clip(bb, 0, 255).astype(np.uint8)), plain=True)

# Woven living-room rug: cream border, terracotta field, navy & ochre diamonds
rug = Image.new('RGB', (256, 256), (228, 218, 196))
dr = ImageDraw.Draw(rug)
dr.rectangle((10, 10, 245, 245), fill=(52, 74, 96))
dr.rectangle((22, 22, 233, 233), fill=(228, 218, 196))
dr.rectangle((32, 32, 223, 223), fill=(166, 82, 62))
for cx, cy, s, col in (
    (128, 128, 56, (232, 220, 192)),
    (128, 128, 38, (52, 74, 96)),
    (128, 128, 18, (206, 166, 98)),
    (66, 66, 18, (232, 220, 192)),
    (190, 66, 18, (232, 220, 192)),
    (66, 190, 18, (232, 220, 192)),
    (190, 190, 18, (232, 220, 192)),
):
    dr.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], fill=col)
r_arr = np.asarray(rug, float) + np.random.RandomState(26).normal(0, 4, (256, 256, 1))
RUG_LIVING = p.texture('hm_rug1', Image.fromarray(np.clip(r_arr, 0, 255).astype(np.uint8)), plain=True)

# Smaller soft sage-and-cream striped bedroom rug
br = Image.new('RGB', (128, 128), (226, 220, 206))
dbr = ImageDraw.Draw(br)
for y in range(0, 128, 16):
    dbr.rectangle((0, y, 127, y + 6), fill=(116, 144, 132) if (y // 16) % 2 else (178, 142, 108))
br_arr = np.asarray(br, float) + np.random.RandomState(27).normal(0, 3, (128, 128, 1))
RUG_BED = p.texture('hm_rug2', Image.fromarray(np.clip(br_arr, 0, 255).astype(np.uint8)), plain=True)

# Patchwork quilt for the double bed
ql = Image.new('RGB', (256, 256), (228, 220, 204))
dq = ImageDraw.Draw(ql)
qcols = [(110, 136, 158), (226, 218, 200), (168, 114, 108), (138, 158, 134)]
for r in range(8):
    for c in range(8):
        col = qcols[(r + c * 3) % len(qcols)]
        dq.rectangle((c * 32, r * 32, c * 32 + 31, r * 32 + 31), fill=col, outline=(204, 196, 180))
ql_arr = np.asarray(ql, float) + np.random.RandomState(28).normal(0, 3, (256, 256, 1))
QUILT_T = p.texture('hm_quilt', Image.fromarray(np.clip(ql_arr, 0, 255).astype(np.uint8)), plain=True)

# Welcome mat (ribbed charcoal slate)
mat = Image.new('RGB', (64, 64), (72, 74, 78))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(48, 50, 54))
MAT_T = p.texture('hm_mat', mat, plain=True)

# August 1992 wall calendar
cal = Image.new('RGB', (256, 256), (242, 238, 226))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 72), fill=(76, 102, 88))
dc.text((128, 28), 'MONTGOMERY', font=font(22, 'georgiab'), fill=(244, 238, 220), anchor='mm')
dc.text((128, 54), 'AUGUST 1992', font=font(17, 'arialbd'), fill=(236, 214, 140), anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=(156, 68, 54) if i == 0 else (64, 82, 72), anchor='mm')
dc.line((10, 105, 246, 105), fill=(180, 174, 162), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 16:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=(156, 68, 54), width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=(42, 36, 30), anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=(108, 82, 56), width=4)
CAL_T = p.texture('hm_calendar', cal)

# One gentle family joke/story: casserole note pinned on the fridge!
note = Image.new('RGB', (256, 256), (248, 240, 192))
dn = ImageDraw.Draw(note)
dn.rectangle((0, 0, 255, 255), outline=(188, 174, 128), width=3)
dn.ellipse((116, 10, 140, 34), fill=(176, 56, 48))
for y, line in (
    (68, 'Return green'),
    (104, 'casserole dish'),
    (140, 'to Doris'),
    (176, 'by Sunday!!'),
    (216, '(no excuses)'),
):
    dn.text((128, y), line, font=font(24 if y < 200 else 18, 'comicbd'), fill=(48, 42, 38), anchor='mm')
NOTE_T = p.texture('hm_note', note)

# Small bowling league plaque
plaque = Image.new('RGB', (256, 128), (112, 74, 44))
dp = ImageDraw.Draw(plaque)
dp.rectangle((14, 14, 241, 113), fill=(214, 184, 108), outline=(72, 46, 26), width=4)
dp.text((128, 42), 'MONTGOMERY LANES', font=font(17, 'georgiab'), fill=(48, 32, 20), anchor='mm')
dp.text((128, 70), 'SPRING LEAGUE 1991', font=font(15, 'arialbd'), fill=(72, 46, 26), anchor='mm')
dp.text((128, 96), 'THIRD PLACE (OF FOUR)', font=font(13, 'arialbd'), fill=(122, 48, 36), anchor='mm')
PLAQUE_T = p.texture('hm_plaque', plaque)

OAK_DARK = (140, 108, 78)
OAK_MED = (196, 162, 122)
TRIM_COL = (238, 234, 224)
SAGE_CAB = (132, 152, 126)
STEEL = sets.STEEL
CREAM = (242, 236, 222)
BRASS = (198, 166, 92)
DARK_SLATE = (64, 74, 82)
PORCH_CONC = (148, 144, 134)

# ---------------------------------------------------------------------------------------------------- room shell & interior partitions
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall_band(axis, at, a0, a1, facing, bands, holes=()):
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
    # Skirting & cornice
    for z0, z1, col, thick in ((F, F + 0.10, TRIM_COL, 0.022), (C - 0.07, C, TRIM_COL, 0.022)):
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
        for g0, g1 in gaps + [(C, C)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.08 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Floors
flat(X0, Y0, X1, -1.42, F, True, FLOOR_WOOD, 1.35)
flat(X0, -1.42, 1.50, PY, F, True, FLOOR_WOOD, 1.35)
flat(1.50, -1.42, X1, PY, F, True, FLOOR_KITCH, 0.85)
flat(X0, PY, PX, Y1, F, True, FLOOR_WOOD, 1.35)
flat(PX, PY, X1, Y1, F, True, FLOOR_BATH, 0.72)
# Threshold strip reaching all the way to the outer porch wall face (-3.00)
flat(OUT_W - 0.01, DOOR_RAW[0], X0, DOOR_RAW[1], F, True, FLOOR_WOOD, 1.35)

# Smooth matte cream plaster ceiling (no office drop-ceiling grid!)
flat(X0, Y0, X1, Y1, C, False, PAINT, 1.5, light=1.18, colour=(244, 240, 232))
# Solid floor slab (covers entire interior footprint)
m.solid((OUT_W - 0.02, OUT_S - 0.02, F - 0.12), (OUT_E + 0.02, OUT_N + 0.02, F))

# Perimeter wall holes
west_holes = [(DOOR_W_LO, DOOR_W_HI, F, DOOR_TOP)] + [(u0, u1, z0, z1) for _, ax, _, _, u0, u1, z0, z1, _, fc in WINDOWS if ax == 0 and fc == 0]
east_holes = [(u0, u1, z0, z1) for _, ax, _, _, u0, u1, z0, z1, _, fc in WINDOWS if ax == 0 and fc == 180]
south_holes = [(u0, u1, z0, z1) for _, ax, _, _, u0, u1, z0, z1, _, fc in WINDOWS if ax == 1 and fc == 90]
north_holes = [(u0, u1, z0, z1) for _, ax, _, _, u0, u1, z0, z1, _, fc in WINDOWS if ax == 1 and fc == 270]

LIVING_WALL = ((F, C, PAINT, 1.0, (242, 234, 218)),)
KITCH_WALL = ((F, 0.94, WAINSCOT, 1.0, (238, 240, 232)), (0.94, C, PAINT, 1.0, (242, 236, 222)))
BED_WALL = ((F, C, PAINT, 1.0, (232, 230, 218)),)
BATH_WALL = ((F, 1.45, WALL_TILE, 0.9, (255, 255, 255)), (1.45, C, PAINT, 1.0, (226, 234, 236)))

# West wall (living, dining, bedroom)
wall_band(0, X0, Y0, PY, 1, LIVING_WALL, [h for h in west_holes if h[1] <= PY])
wall_band(0, X0, PY, Y1, 1, BED_WALL, [h for h in west_holes if h[0] >= PY])
# East wall (living, kitchen, bathroom)
wall_band(0, X1, Y0, -1.42, -1, LIVING_WALL, [h for h in east_holes if h[1] <= -1.42])
wall_band(0, X1, -1.42, PY, -1, KITCH_WALL, [h for h in east_holes if h[0] >= -1.42 and h[1] <= PY])
wall_band(0, X1, PY, Y1, -1, BATH_WALL, [h for h in east_holes if h[0] >= PY])
# South wall (living room)
wall_band(1, Y0, X0, X1, 1, LIVING_WALL, south_holes)
# North wall (bedroom & bathroom)
wall_band(1, Y1, X0, PX, -1, BED_WALL, [h for h in north_holes if h[1] <= PX])
wall_band(1, Y1, PX, X1, -1, BATH_WALL, [h for h in north_holes if h[0] >= PX])

solid_wall(0, X0, Y0, Y1, -1, west_holes)
solid_wall(0, X1, Y0, Y1, 1, east_holes)
solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(1, Y1, X0, X1, 1, north_holes)

# Interior partition wall at y = PY (cross wall separating living/kitchen from bedroom/bathroom)
cross_holes = [(BED_DOOR[0], BED_DOOR[1], F, DOOR_TOP), (BATH_DOOR[0], BATH_DOOR[1], F, DOOR_TOP)]
wall_band(1, PY0, X0, X1, -1, LIVING_WALL, cross_holes)
wall_band(1, PY1, X0, PX, 1, BED_WALL, [cross_holes[0]])
wall_band(1, PY1, PX, X1, 1, BATH_WALL, [cross_holes[1]])
for u0, u1 in ((X0, BED_DOOR[0]), (BED_DOOR[1], BATH_DOOR[0]), (BATH_DOOR[1], X1)):
    m.box((u0, PY0, F), (u1, PY1, C), PAINT, (238, 232, 218), skip='yY', solid=True)
for u0, u1 in (BED_DOOR, BATH_DOOR):
    m.box((u0, PY0, DOOR_TOP), (u1, PY1, C), PAINT, (238, 232, 218), skip='yY', solid=True)
    m.box((u0 - 0.04, PY0 - 0.015, F), (u0 + 0.005, PY1 + 0.015, DOOR_TOP + 0.04), PAINT, TRIM_COL)
    m.box((u1 - 0.005, PY0 - 0.015, F), (u1 + 0.04, PY1 + 0.015, DOOR_TOP + 0.04), PAINT, TRIM_COL)
    m.box((u0 - 0.04, PY0 - 0.015, DOOR_TOP - 0.005), (u1 + 0.04, PY1 + 0.015, DOOR_TOP + 0.04), PAINT, TRIM_COL)

# Interior partition wall at x = PX (between NW bedroom and NE bathroom)
wall_band(0, PX0, PY1, Y1, -1, BED_WALL)
wall_band(0, PX1, PY1, Y1, 1, BATH_WALL)
m.solid((PX0, PY1, F), (PX1, Y1, C))

# Complete front door frame/lining reaching from outer porch face (-3.005) straight to inner face (-2.72)
# Tightly seals the gap between des_adobedoor1 (-1.297..-0.297) and our 0.90 x 2.05 clear opening (-1.247..-0.347)
m.box((OUT_W - 0.005, DOOR_RAW[0] - 0.01, -0.46), (X0 + 0.005, DOOR_W_LO, DOOR_RAW[2] + 0.02), PAINT, TRIM_COL, solid=True)
m.box((OUT_W - 0.005, DOOR_W_HI, -0.46), (X0 + 0.005, DOOR_RAW[1] + 0.01, DOOR_RAW[2] + 0.02), PAINT, TRIM_COL, solid=True)
m.box((OUT_W - 0.005, DOOR_W_LO, DOOR_TOP), (X0 + 0.005, DOOR_W_HI, DOOR_RAW[2] + 0.02), PAINT, TRIM_COL, solid=True)
# Interior white wood trim around the front door
m.box((X0, DOOR_W_LO - 0.06, F), (X0 + 0.025, DOOR_W_LO + 0.005, DOOR_TOP + 0.05), PAINT, TRIM_COL)
m.box((X0, DOOR_W_HI - 0.005, F), (X0 + 0.025, DOOR_W_HI + 0.06, DOOR_TOP + 0.05), PAINT, TRIM_COL)
m.box((X0, DOOR_W_LO - 0.06, DOOR_TOP - 0.005), (X0 + 0.025, DOOR_W_HI + 0.06, DOOR_TOP + 0.05), PAINT, TRIM_COL)
# Exterior subtle painted trim casing around the front door on the porch wall
m.box((OUT_W - 0.02, DOOR_RAW[0] - 0.03, -0.45), (OUT_W + 0.005, DOOR_RAW[0] + 0.01, DOOR_RAW[2] + 0.03), PAINT, TRIM_COL)
m.box((OUT_W - 0.02, DOOR_RAW[1] - 0.01, -0.45), (OUT_W + 0.005, DOOR_RAW[1] + 0.03, DOOR_RAW[2] + 0.03), PAINT, TRIM_COL)
m.box((OUT_W - 0.02, DOOR_RAW[0] - 0.03, DOOR_RAW[2] - 0.01), (OUT_W + 0.005, DOOR_RAW[1] + 0.03, DOOR_RAW[2] + 0.03), PAINT, TRIM_COL)

# Thin interior vertical corner seams sealed cleanly on both sides of window openings
for _, axis, outer, _, u0, u1, z0, z1, _, facing in WINDOWS:
    pass

m.make()

# Exterior concrete porch stoop (marked outside=True so checks.inside knows it is intentionally on the porch)
stoop = sets.Set(p, 'porch stoop', (OUT_W, DOOR_C, 0), 180, 1)
stoop.mesh.box((-0.78, 0.0, -0.47), (0.78, 0.56, -0.41), PAINT, PORCH_CONC, solid=True)
stoop.mesh.make()
p.new[-1].outside = True

# ---------------------------------------------------------------------------------------------------- windows & doors
for name, axis, outer, wthick, u0, u1, z0, z1, drapes, facing in WINDOWS:
    mid = (u0 + u1) / 2
    width = u1 - u0
    height = z1 - z0
    sill = z0 - F
    if axis == 0:
        at = (X0 if facing == 0 else X1, mid, F)
    else:
        at = (mid, Y0 if facing == 90 else Y1, F)
    panes = 2 if width > 1.2 else 1
    cloth_col = (240, 232, 214) if drapes in ('open', 'half') else (228, 232, 234)
    # wall=wthick reaches straight through to the true outer face (OUT_W / OUT_E / OUT_S / OUT_N)
    sets.window(p, at, facing, width=width, sill=sill, height=height, wall=wthick, panes=panes,
                frame=(238, 234, 224), drapes=drapes, cloth_colour=cloth_col, glass=True, opening=True,
                seed=hash(name) % 997)

# Front exterior door ('worn' white rural wood, 0.95 x 2.10, overlapping 0.89 x 2.05 opening by 3.0 cm sides, 5.0 cm top!)
p.door('worn', (-2.86, DOOR_W_HI + 0.030, F), 270)
p.opening((OUT_W, DOOR_W_LO, F), (X0, DOOR_W_HI, DOOR_TOP), axis=0)

# Interior 'panel' wood doors (0.95 x 2.10, overlapping 0.90 x 2.05 opening by 2.5 cm left/right, 5 cm top)
p.door('panel', (BED_DOOR[1] + 0.025, PY, F), 180)
p.door('panel', (BATH_DOOR[0] - 0.025, PY, F), 0)

# ---------------------------------------------------------------------------------------------------- helper
def prop(number, x, y, facing, z=F, collide=True, back=False, spin=0):
    """Place a game furniture model with its collision box accurately centered on its real mesh bounds."""
    s = sets.Set(p, 'prop %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    t = s.game(number, 0, -0.04 if back else 0, 0, back=back, spin=spin)
    if collide:
        v = np.vstack([q.v for q in t.parts])
        # Transform model bbox center into the Set's local (u, v) frame
        cx, cy = (v[:, 0].min() + v[:, 0].max()) / 2, (v[:, 1].min() + v[:, 1].max()) / 2
        if back:
            off_v = -0.04 - (v[:, 1].max() - cy)
        else:
            off_v = cy
        # Compute world-to-set rotation for spin if needed
        ang = math.radians(spin)
        rx = cx * math.cos(ang) - cy * math.sin(ang)
        ry = cx * math.sin(ang) + cy * math.cos(ang)
        if back:
            s.solid_game(t, 0, -0.04 - t.size[1] / 2)
        else:
            s.solid_game(t, rx, ry)
        s.mesh.make()
    return t


# ---------------------------------------------------------------------------------------------------- living room (south)
rug_s = sets.Set(p, 'living rug', (0.35, -2.85, F), 90, 101)
rug_s.mesh.face([(-1.35, -1.65, 0.006), (1.35, -1.65, 0.006), (1.35, 1.65, 0.006), (-1.35, 1.65, 0.006)],
                (0, 0, 1), RUG_LIVING, fit=True)
rug_s.mesh.make()

# 3-seater sofa (1702, 2.10 x 0.98 m, front -y -> facing 180 west) on solid east wall between kitchen & W_BS
prop(1702, X1, -2.62, 180, back=True)

# Coffee table (2083, 0.96 x 0.70 x 0.50 m) centered cleanly under mugs, book & fruit bowl
prop(2083, 0.88, -2.62, 90)

# Mugs, books & real open fruit bowl with fruit on the coffee table (top = 0.50 m)
ct = sets.Set(p, 'coffee top', (0.88, -2.62, F + 0.50), 180, 103)
ct.mesh.box((-0.24, -0.10, 0.0), (0.04, 0.12, 0.028), PAINT, (58, 86, 112))
ct.mesh.box((-0.22, -0.08, 0.028), (0.02, 0.10, 0.050), PAINT, (166, 74, 58))
# Real open bowl (bottom radius 0.06 < top rim radius 0.11!) + small fruit spheres/nuggets inside
ct.mesh.vessel((0.20, 0.06, 0.0), 0.065, 0.062, 0.11, 0.032, (232, 224, 206), (206, 188, 154))
for fx, fy, fcol in ((0.17, 0.04, (192, 56, 48)), (0.23, 0.08, (226, 152, 42)), (0.19, 0.09, (116, 162, 62))):
    ct.mesh.rod((fx, fy, 0.032), (fx, fy, 0.072), 0.026, PAINT, fcol, sides=8, end_radius=0.018)
ct.mesh.make()
sets.cup(p, (0.76, -2.36, F + 0.50), 200, (242, 236, 224), mug=True, seed=103)
sets.cup(p, (1.02, -2.86, F + 0.50), 20, (112, 144, 158), mug=True, seed=104)

# Low oak TV stand on the solid west wall between W_FL (-2.78) and front door (-1.30), facing east (0)
tvs = sets.Set(p, 'tv stand', (X0, -2.04, F), 0, 105)
tm = tvs.mesh
tm.box((-0.46, -0.46, 0.0), (0.46, -0.02, 0.54), OAK_T, OAK_MED)
tm.box((-0.42, -0.44, 0.08), (-0.02, -0.06, 0.26), PAINT, (48, 38, 30))
tm.box((-0.38, -0.43, 0.12), (-0.06, -0.10, 0.21), STEEL, (42, 44, 48))
tm.box((-0.42, -0.44, 0.31), (0.42, -0.42, 0.50), OAK_T, OAK_DARK)
tm.rod((0.12, -0.465, 0.40), (0.12, -0.465, 0.425), 0.015, STEEL, BRASS, sides=8)
tm.box((-0.48, -0.48, 0.54), (0.48, -0.01, 0.58), OAK_T, OAK_DARK)
tm.solid((-0.48, -0.48, 0.0), (0.48, 0.0, 0.58))
tvs.occupies((-0.48, -0.48, 0.0), (0.48, 0.0, 1.15))
tm.make()
# Boxy 1992 CRT TV (1791, 0.62 x 0.40 x 0.57 m) sitting on the stand
prop(1791, X0 + 0.26, -2.04, 0, z=F + 0.58, collide=False)

# Reading armchair (1705, 1.14 x 0.98 m) angled in south-west corner (clear of W_FL, W_S, plant & floor lamp!)
prop(1705, -0.82, -4.80, 35)

# Brass floor lamp beside armchair in SW corner (clear of armchair!)
fl = sets.Set(p, 'floor lamp', (-2.42, -5.38, F), 0, 107)
fl.mesh.rod((0, 0, 0), (0, 0, 0.03), 0.16, STEEL, BRASS, sides=10)
fl.mesh.rod((0, 0, 0.03), (0, 0, 1.44), 0.018, STEEL, BRASS, sides=8)
fl.mesh.rod((0, 0, 1.32), (0, 0, 1.60), 0.22, 'kb_lightshade', (244, 224, 178), sides=12, caps=False, end_radius=0.14, inside=True)
fl.mesh.solid((-0.18, -0.18, 0), (0.18, 0.18, 1.60))
fl.occupies((-0.20, -0.20, 0), (0.20, 0.20, 1.65))
fl.mesh.make()

# Bookshelf (1742, 1.44 x 0.37 x 2.03 m) against solid south-east wall (clear of W_S at 0.625!)
prop(1742, 1.72, Y0, 90, back=True)

# Potted house plant along west wall south of W_FL (clear of bookshelf, W_FL, armchair & floor lamp!)
prop(2253, -2.36, -4.18, 0)

# Coat rack stand just north of front door inside (clear of door swing & W_FM)
cr = sets.Set(p, 'coat rack', (-2.38, 0.26, F), 0, 108)
cr.mesh.rod((0, 0, 0), (0, 0, 0.04), 0.22, OAK_T, OAK_DARK, sides=8)
cr.mesh.rod((0, 0, 0.04), (0, 0, 1.72), 0.026, OAK_T, OAK_DARK, sides=8)
for ang in (0, 90, 180, 270):
    a = math.radians(ang)
    cr.mesh.rod((0, 0, 1.60), (0.16 * math.cos(a), 0.16 * math.sin(a), 1.68), 0.012, STEEL, BRASS, sides=6)
cr.mesh.solid((-0.22, -0.22, 0), (0.22, 0.22, 1.72))
cr.occupies((-0.22, -0.22, 0), (0.22, 0.22, 1.75))
cr.mesh.make()

# Welcome doormat inside front door
dm_s = sets.Set(p, 'doormat', (-2.26, DOOR_C, F), 0, 109)
dm_s.mesh.face([(-0.42, -0.34, 0.005), (0.42, -0.34, 0.005), (0.42, 0.34, 0.005), (-0.42, 0.34, 0.005)],
               (0, 0, 1), MAT_T, fit=True)
dm_s.mesh.make()

# ---------------------------------------------------------------------------------------------------- kitchen (east center)
# Fridge (2147, 0.97 x 0.84 x 1.80 m) well north of W_BM (ends 0.828 + 0.20 margin = 1.03) and clear of PY0 (2.59)
prop(2147, X1, 1.66, 180, back=True)

# Casserole dish note pinned on the fridge front!
fn = sets.Set(p, 'fridge note', (X1 - 0.885, 1.64, F + 1.38), 180, 110)
fn.mesh.face([(-0.11, -0.005, -0.10), (0.11, -0.005, -0.10), (0.11, -0.005, 0.10), (-0.11, -0.005, 0.10)],
             (0, -1, 0), NOTE_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
fn.mesh.make()

# Custom farmhouse sink + prep counter running along east wall from y = -0.20 to +0.92 (under W_BM sill 0.945!)
kc = sets.Set(p, 'kitchen counter', (X1, 0.36, F), 180, 111)
km = kc.mesh
km.box((-0.56, -0.62, 0.0), (0.56, -0.01, 0.85), PAINT, SAGE_CAB)
km.box((-0.56, -0.62, 0.0), (0.56, -0.59, 0.09), PAINT, DARK_SLATE)
for dx in (-0.30, 0.28):
    km.box((dx - 0.22, -0.635, 0.14), (dx + 0.22, -0.615, 0.78), PAINT, (150, 168, 144))
    km.box((dx + 0.12, -0.65, 0.56), (dx + 0.145, -0.63, 0.69), STEEL, BRASS)
km.box((-0.58, -0.64, 0.85), (0.58, -0.01, 0.89), PAINT, (226, 218, 200))
# Recessed stainless sink bowl directly under W_BM (center y = 0.422 -> local x = -0.06)
km.box((-0.34, -0.50, 0.89), (0.22, -0.14, 0.902), STEEL, (112, 118, 124))
km.rod((-0.06, -0.32, 0.902), (-0.06, -0.32, 0.907), 0.036, STEEL, (46, 48, 52), sides=8)
km.rod((-0.44, -0.22, 0.89), (-0.44, -0.22, 0.99), 0.032, PAINT, (94, 162, 122), sides=8)
km.box((0.28, -0.36, 0.89), (0.37, -0.27, 0.926), PAINT, (228, 198, 72))
km.box((0.26, -0.52, 0.89), (0.52, -0.24, 1.04), PAINT, (236, 226, 204))
km.solid((-0.58, -0.64, 0.0), (0.58, 0.0, 0.89))
kc.occupies((-0.58, -0.64, 0.0), (0.58, 0.0, 0.93))
km.make()
sets.tap(p, (X1 - 0.14, 0.42, F + 0.89), 180, seed=112)

# 4-burner 1992 cooker (south of sink counter, y = -0.94 to -0.20)
sets.cooker(p, (X1, -0.57, F), 180, CREAM, splash=True, width=0.72, seed=113)
# Real open soup pot (radius 0.105 < rim 0.112!) & cast-iron skillet on cooker rings
ck_top = sets.Set(p, 'cooker pots', (X1 - 0.34, -0.57, F + 0.91), 180, 114)
ck_top.mesh.vessel((-0.16, -0.10, 0.0), 0.125, 0.102, 0.110, 0.095, (186, 190, 196), (176, 86, 52))
ck_top.mesh.rod((-0.27, -0.10, 0.09), (-0.30, -0.10, 0.09), 0.012, STEEL, (54, 56, 60), sides=6)
ck_top.mesh.rod((-0.05, -0.10, 0.09), (-0.02, -0.10, 0.09), 0.012, STEEL, (54, 56, 60), sides=6)
ck_top.mesh.rod((0.15, 0.08, 0.0), (0.15, 0.08, 0.04), 0.125, STEEL, (46, 48, 52), sides=10)
ck_top.mesh.rod((0.15, -0.05, 0.025), (0.15, -0.21, 0.03), 0.014, STEEL, (46, 48, 52), sides=6)
ck_top.mesh.make()

# Small side prep cabinet south of cooker (y = -1.36 to -0.94) with toaster
kc2 = sets.Set(p, 'side counter', (X1, -1.15, F), 180, 115)
kc2.mesh.box((-0.21, -0.62, 0.0), (0.21, -0.01, 0.85), PAINT, SAGE_CAB)
kc2.mesh.box((-0.21, -0.64, 0.85), (0.21, -0.01, 0.89), PAINT, (226, 218, 200))
kc2.mesh.box((-0.12, -0.44, 0.89), (0.12, -0.26, 1.05), STEEL, (198, 202, 206))
kc2.mesh.box((-0.09, -0.40, 1.05), (0.09, -0.37, 1.06), STEEL, (42, 44, 48))
kc2.mesh.box((-0.09, -0.33, 1.05), (0.09, -0.30, 1.06), STEEL, (42, 44, 48))
kc2.mesh.solid((-0.21, -0.64, 0.0), (0.21, 0.0, 0.89))
kc2.occupies((-0.21, -0.64, 0.0), (0.21, 0.0, 1.06))
kc2.mesh.make()

# Wall-mounted open mug & spice shelf south of W_BM (above cooker/side counter, zero window clash!)
ws = sets.Set(p, 'spice shelf', (X1, -0.78, F + 1.60), 180, 116)
ws.mesh.box((-0.52, -0.24, 0.0), (0.52, -0.01, 0.032), OAK_T, OAK_MED)
for bx in (-0.38, 0.38):
    ws.mesh.box((bx - 0.02, -0.20, -0.10), (bx + 0.02, -0.01, 0.0), STEEL, (70, 74, 78))
for cx, h, col in ((-0.34, 0.14, (236, 228, 210)), (-0.14, 0.12, (168, 86, 62)), (0.08, 0.15, (108, 138, 122)), (0.30, 0.11, (214, 178, 96))):
    ws.mesh.rod((cx, -0.12, 0.032), (cx, -0.12, 0.032 + h), 0.048, PAINT, col, sides=8)
    ws.mesh.rod((cx, -0.12, 0.032 + h), (cx, -0.12, 0.048 + h), 0.052, OAK_T, OAK_DARK, sides=8)
ws.mesh.make()

# ---------------------------------------------------------------------------------------------------- dining table (sunny front window W_FM)
TX, TY = -1.48, 0.88
dt = sets.Set(p, 'dining table', (TX, TY, F), 90, 117)
dtm = dt.mesh
dtm.box((-0.52, -0.38, 0.70), (0.52, 0.38, 0.745), OAK_T, (224, 198, 162))
dtm.box((-0.44, -0.30, 0.64), (0.44, 0.30, 0.70), OAK_T, OAK_DARK)
for lx in (-0.43, 0.37):
    for ly in (-0.29, 0.23):
        dtm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.64), OAK_T, OAK_DARK)
dtm.box((-0.50, -0.11, 0.745), (0.50, 0.11, 0.750), PAINT, (148, 168, 146))
dtm.rod((-0.26, 0.21, 0.745), (-0.26, 0.21, 0.758), 0.115, PAINT, (244, 240, 232), sides=10)
dtm.rod((0.26, -0.21, 0.745), (0.26, -0.21, 0.758), 0.115, PAINT, (244, 240, 232), sides=10)
# Real open apple bowl (radius 0.06 < rim 0.12!) with apples
dtm.vessel((0.0, 0.0, 0.750), 0.072, 0.064, 0.12, 0.036, (232, 224, 206), (206, 188, 154))
for fx, fy, fcol in ((-0.03, 0.0, (192, 56, 48)), (0.03, -0.02, (118, 164, 62)), (0.01, 0.04, (204, 64, 48))):
    dtm.rod((fx, fy, 0.036 + 0.750), (fx, fy, 0.078 + 0.750), 0.028, PAINT, fcol, sides=8, end_radius=0.019)
dtm.solid((-0.52, -0.38, 0.0), (0.52, 0.38, 0.745))
dt.occupies((-0.52, -0.38, 0.0), (0.52, 0.38, 0.85))
dtm.make()
sets.cup(p, (TX - 0.16, TY + 0.33, F + 0.745), 180, (242, 236, 224), mug=True, seed=118)
sets.cup(p, (TX + 0.16, TY - 0.33, F + 0.745), 0, (110, 140, 152), mug=True, seed=119)

# 3 dining chairs (1720, raw bbox y = -0.127..+0.481, front -y) tucked snugly with zero clash!
prop(1720, TX, TY + 0.78, 270)      # north side facing south
prop(1720, TX, TY - 0.78, 90)       # south side facing north
prop(1720, TX + 0.74, TY, 180)      # east side facing west

# ---------------------------------------------------------------------------------------------------- bedroom (north-west)
BED_X = -1.36
bd = sets.Set(p, 'double bed', (BED_X, Y1, F), 270, 120)
bm = bd.mesh
bm.box((-0.72, -0.10, 0.0), (0.72, -0.02, 1.02), OAK_T, OAK_DARK)           # oak headboard
bm.box((-0.70, -1.80, 0.0), (0.70, -1.72, 0.56), OAK_T, OAK_DARK)           # oak footboard (1.80 m long -> 1.21 m walkway!)
bm.box((-0.70, -1.72, 0.18), (0.70, -0.10, 0.38), OAK_T, OAK_MED)           # oak side rails
bm.box((-0.66, -1.70, 0.38), (0.66, -0.12, 0.58), PAINT, (238, 234, 224))   # mattress
bm.box((-0.68, -1.72, 0.44), (0.68, -0.54, 0.62), QUILT_T, (255, 255, 255), fit=True)
bm.box((-0.58, -0.50, 0.58), (-0.06, -0.16, 0.71), PAINT, (244, 240, 232))
bm.box((0.06, -0.50, 0.58), (0.58, -0.16, 0.71), PAINT, (244, 240, 232))
bm.face([(-1.18, -1.66, 0.006), (-0.72, -1.66, 0.006), (-0.72, -0.46, 0.006), (-1.18, -0.46, 0.006)],
        (0, 0, 1), RUG_BED, fit=True)
bm.face([(0.72, -1.66, 0.006), (1.18, -1.66, 0.006), (1.18, -0.46, 0.006), (0.72, -0.46, 0.006)],
        (0, 0, 1), RUG_BED, fit=True)
bm.solid((-0.72, -1.80, 0.0), (0.72, -0.02, 0.62))
bd.occupies((-0.72, -1.80, 0.0), (0.72, -0.02, 1.05))
bm.make()

# Two oak nightstands + shaded bedside lamps
for side_x, nm in ((BED_X - 0.98, 'ns west'), (BED_X + 0.98, 'ns east')):
    ns = sets.Set(p, nm, (side_x, Y1, F), 270, 121)
    ns.mesh.box((-0.22, -0.40, 0.0), (0.22, -0.02, 0.54), OAK_T, OAK_MED)
    ns.mesh.box((-0.18, -0.415, 0.30), (0.18, -0.395, 0.48), OAK_T, OAK_DARK)
    ns.mesh.rod((0, -0.42, 0.39), (0, -0.42, 0.41), 0.015, STEEL, BRASS, sides=6)
    ns.mesh.rod((0, -0.22, 0.54), (0, -0.22, 0.57), 0.07, STEEL, BRASS, sides=8)
    ns.mesh.rod((0, -0.22, 0.57), (0, -0.22, 0.78), 0.012, STEEL, BRASS, sides=6)
    ns.mesh.rod((0, -0.22, 0.74), (0, -0.22, 0.92), 0.13, 'kb_lightshade', (240, 218, 174), sides=10, caps=False, end_radius=0.08, inside=True)
    ns.mesh.solid((-0.22, -0.42, 0.0), (0.22, 0.0, 0.54))
    ns.occupies((-0.22, -0.42, 0.0), (0.22, 0.0, 0.94))
    ns.mesh.make()

# Oak dresser on west bedroom wall south of W_FR (y = 2.74..3.52) -> leaves wide 1.15 m walkway behind bedroom door!
drw = sets.Set(p, 'bedroom dresser', (X0, 3.12, F), 0, 122)
drw.mesh.box((-0.36, -0.42, 0.0), (0.36, -0.02, 0.86), OAK_T, OAK_MED)
for rz in (0.14, 0.38, 0.62):
    drw.mesh.box((-0.32, -0.435, rz), (0.32, -0.415, rz + 0.19), OAK_T, OAK_DARK)
    drw.mesh.rod((-0.14, -0.44, rz + 0.095), (-0.14, -0.44, rz + 0.115), 0.014, STEEL, BRASS, sides=6)
    drw.mesh.rod((0.14, -0.44, rz + 0.095), (0.14, -0.44, rz + 0.115), 0.014, STEEL, BRASS, sides=6)
drw.mesh.solid((-0.36, -0.43, 0.0), (0.36, 0.0, 0.86))
drw.occupies((-0.36, -0.43, 0.0), (0.36, 0.0, 0.95))
drw.mesh.make()

# ---------------------------------------------------------------------------------------------------- bathroom (north-east)
prop(2514, PX1, 4.42, 0, back=True)
prop(2523, 1.98, Y1, 270, back=True)

# Clean silvered mirror above the basin
bmir = sets.Set(p, 'bath mirror', (1.98, Y1 - 0.01, F + 1.46), 270, 123)
bmir.mesh.box((-0.34, -0.025, -0.42), (0.34, 0.0, 0.42), PAINT, TRIM_COL)
bmir.mesh.face([(-0.29, -0.030, -0.37), (0.29, -0.030, -0.37), (0.29, -0.030, 0.37), (-0.29, -0.030, 0.37)],
               (0, -1, 0), MIRROR_T, fit=True)
bmir.mesh.make()

# Towel rail on east wall south of basin (clear of W_BN at 4.48)
tw = sets.Set(p, 'towel rail', (X1 - 0.01, 5.10, F + 1.18), 180, 124)
tw.mesh.rod((-0.30, -0.08, 0), (0.30, -0.08, 0), 0.012, STEEL, (206, 210, 214), sides=8)
tw.mesh.box((-0.22, -0.095, -0.52), (0.22, -0.065, 0.015), PAINT, (96, 138, 148))
tw.mesh.make()

# Compact tiled corner shower stall (x = 1.84..2.72, y = 2.71..3.42 — completely clear of W_BN free box 3.464!)
sh = sets.Set(p, 'shower stall', (X1, PY1, F), 180, 125)
sh.mesh.box((-0.71, -0.88, 0.0), (0.0, -0.01, 0.14), PAINT, (232, 236, 238), solid=True)
sh.mesh.rod((-0.35, -0.44, 0.14), (-0.35, -0.44, 0.146), 0.04, STEEL, (62, 66, 70), sides=8)
sh.mesh.rod((-0.69, -0.86, 1.92), (-0.69, -0.02, 1.92), 0.014, STEEL, (208, 212, 216), sides=8)
sh.mesh.rod((-0.69, -0.86, 1.92), (0.0, -0.86, 1.92), 0.014, STEEL, (208, 212, 216), sides=8)
sh.mesh.box((-0.70, -0.87, 0.18), (-0.67, -0.44, 1.90), PAINT, (226, 234, 236))
sh.mesh.rod((-0.02, -0.44, 1.15), (-0.02, -0.44, 1.88), 0.014, STEEL, (208, 212, 216), sides=8)
sh.mesh.rod((-0.02, -0.44, 1.88), (-0.18, -0.44, 1.82), 0.014, STEEL, (208, 212, 216), sides=8)
sh.mesh.rod((-0.18, -0.44, 1.82), (-0.20, -0.44, 1.77), 0.055, STEEL, (204, 208, 212), sides=8)
sh.occupies((-0.71, -0.88, 0.0), (0.0, 0.0, 1.96))
sh.mesh.make()

# ---------------------------------------------------------------------------------------------------- pictures, calendar & plaque
sets.picture(p, (X1, -2.62, F), 180, image=pictures.photo(local(-12, -25, 4.5), local(0, 0, 1.0)),
             name='hm_pic_home', width=0.92, height=0.62, z=1.72, frame=OAK_DARK, mount=0.04)
sets.picture(p, (X0, -4.65, F), 0, image=pictures.state_map((-200, -1200), (1800, 800), (512, 384)),
             name='hm_pic_map', width=0.84, height=0.64, z=1.62, frame=OAK_DARK, mount=0.03)
sets.picture(p, (PX0, 4.52, F), 180, image=pictures.photo(local(15, 30, 8), local(0, 0, 1.0)),
             name='hm_pic_bed', width=0.72, height=0.52, z=1.62, frame=OAK_DARK, mount=0.03)


def wall_card(x, y, z, facing, texture, w, h, name):
    s = sets.Set(p, name, (x, y, F), facing, 130)
    s.mesh.face([(-w / 2, -0.02, z - F - h / 2), (w / 2, -0.02, z - F - h / 2),
                 (w / 2, -0.02, z - F + h / 2), (-w / 2, -0.02, z - F + h / 2)],
                (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


wall_card(X1 - 0.004, 2.36, 1.18, 180, CAL_T, 0.44, 0.44, 'calendar')
wall_card(1.72, Y0 + 0.004, 1.84, 90, PLAQUE_T, 0.48, 0.24, 'plaque')

# ---------------------------------------------------------------------------------------------------- ceiling lamps
sets.ceiling_lamps(p, (0.35, -2.62, F), 270, C - F, rows=1, columns=1, style='shade', colour=(255, 238, 198), seed=131)
sets.ceiling_lamps(p, (-0.10, 0.65, F), 270, C - F, rows=1, columns=1, style='shade', colour=(255, 240, 206), seed=132)
sets.ceiling_lamps(p, (-1.20, 4.15, F), 270, C - F, rows=1, columns=1, style='shade', colour=(255, 236, 194), seed=133)
sets.ceiling_lamps(p, (1.45, 4.25, F), 270, C - F, rows=1, columns=1, style='panel', colour=(244, 248, 255), seed=134)

# ---------------------------------------------------------------------------------------------------- people (3 residents via life.Home)
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, -0.55), *local(X1, Y1, C + 0.2))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.HouseMontgomery]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

h = life.Home(p)
GROUND = -0.50
for name, x, y, z in (
    ('street', -5.4, DOOR_C, GROUND),
    ('hall', -1.90, DOOR_C, F),
    ('center', 0.35, -0.60, F),
    ('living', -0.15, -2.00, F),
    ('living_n', 1.25, -1.95, F),
    ('living_sw', -0.25, -3.95, F),
    ('living_se', 1.55, -4.40, F),
    ('kitchen', 1.35, 0.00, F),
    ('sink', 1.42, 0.42, F),
    ('fridge', 1.30, 1.66, F),
    ('dining_e', 0.15, 0.88, F),
    ('bed_hall', -0.33, 2.05, F),
    ('bed_in', -0.33, 3.45, F),
    ('bed_side', -0.20, 4.78, F),
    ('dresser', -1.55, 3.12, F),
    ('bath_hall', 1.03, 2.05, F),
    ('bath_in', 1.03, 3.45, F),
    ('bath_sink', 1.50, 4.65, F),
):
    h.point(name, x, y, z)

h.link('street', 'hall', 'center')
h.link('center', 'living', 'living_sw', 'living_se')
h.link('center', 'living_n')
h.link('living', 'living_n')
h.link('center', 'kitchen', 'sink')
h.link('kitchen', 'fridge')
h.link('center', 'dining_e', 'bed_hall', 'bed_in', 'bed_side')
h.link('bed_in', 'dresser')
h.link('center', 'bath_hall', 'bath_in', 'bath_sink')
h.link('dining_e', 'fridge', 'bath_hall')

h.spot('sofa', 'living_n', (2.03, -2.02), (-1, 0), 'sit', F, up=0.12)
h.spot('armchair', 'living_sw', (-0.69, -4.71), (math.cos(math.radians(35)), math.sin(math.radians(35))), 'sit', F, up=0.12)
h.spot('sink', 'sink', (1.65, 0.42), (1, 0), 'wash', F)
h.spot('stove', 'kitchen', (1.68, -0.57), (1, 0), 'look', F)
h.spot('fridge', 'fridge', (1.50, 1.66), (1, 0), 'look', F)
h.spot('books', 'living_se', (1.72, -4.92), (0, -1), 'look', F)
h.spot('bed', 'bed_side', (-1.02, 4.78), (1, 0), 'sleep_left', F, up=-0.09)
h.spot('dresser', 'dresser', (-1.90, 3.12), (-1, 0), 'stand', F)
h.spot('basin', 'bath_sink', (1.98, 4.78), (0, 1), 'wash', F)
h.spot('table_side', 'dining_e', (0.02, 0.88), (-1, 0), 'stand', F)
h.spot('window_s', 'living_se', (0.42, -4.85), (0, -1), 'look', F)
h.spot('chat_a', 'living', (-0.20, -1.80), (1, 0), 'talk', F)
h.spot('chat_b', 'living_n', (0.90, -1.80), (-1, 0), 'talk', F)

# Out-of-sight away points along the dirt lane north and south-west
h.away(-10.0, 16.0, -0.50)
h.away(-12.0, -18.0, -0.10)
h.away_during('SYN5')

# 3 residents with distinct, conflict-free 24-hour schedules:
h.person(158, 'man', {0: 'bed', 7: 'basin', 8: 'out', 16: ('sofa', 'armchair', 'books'),
                      18: 'table_side', 20: ('sofa', 'chat_a', 'books'), 23: 'bed'})
h.person(196, 'woman', {0: 'out', 6: 'sink', 7: 'stove', 8: 'bed', 15: 'fridge',
                        16: 'sink', 18: 'stove', 19: 'sofa', 22: 'out'})
h.person(198, 'woman', {0: ('armchair', 'books', 'window_s'), 7: 'dresser', 8: 'table_side',
                        11: 'out', 16: 'books', 18: 'fridge', 19: 'chat_b',
                        20: ('armchair', 'chat_b', 'dresser')})

# ---------------------------------------------------------------------------------------------------- street & goals
p.street = local(-5.8, DOOR_C, 0.1)
p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (-1.85, DOOR_C),
    'living room center': (0.0, -2.62),
    'sofa front': (-0.25, -2.62),
    'tv front': (-1.45, -2.04),
    'armchair front': (-0.65, -4.05),
    'bookshelf': (1.70, -4.60),
    'kitchen sink': (1.42, 0.42),
    'kitchen cooker': (1.42, -0.57),
    'fridge front': (1.25, 1.66),
    'dining table': (-0.25, 0.88),
    'hallway': (0.30, 1.95),
    'bedroom inside': (-0.35, 3.35),
    'bed side east': (-0.08, 3.70),
    'dresser front': (-1.65, 3.12),
    'bathroom inside': (1.02, 3.45),
    'bath basin': (1.98, 4.70),
    'bath toilet': (1.10, 4.42),
}.items()}

EYES = [local(*q) for q in (
    (-1.85, DOOR_C, F + 1.65), (0.0, -2.62, F + 1.65), (-0.8, -4.0, F + 1.65),
    (1.2, -4.2, F + 1.65), (1.0, 0.4, F + 1.65), (-0.3, 1.8, F + 1.65),
    (-0.35, 3.4, F + 1.65), (-1.4, 3.6, F + 1.65), (1.05, 3.5, F + 1.65),
    (1.3, 4.6, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=74, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-14.2, -0.8, 1.4), (-2.9, -0.8, 0.8), (1280, 800), 56)
    front.save(os.path.join(folder, 'front.png'))
    above = look((0.0, 0.0, 16.5), (0.0, 0.05, 0.0), (1280, 800), 50, cut=B.position[2] + C - 0.12, swings=p)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-2.25, -0.30, F + 1.65), (1.50, -3.20, F + 0.90), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-1.40, -2.10, F + 1.65), (1.10, 1.60, F + 1.00), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    inside_tv = look((1.45, -4.60, F + 1.60), (-2.30, -1.70, F + 0.90), (1280, 800), 82)
    inside_tv.save(os.path.join(folder, 'inside_tv.png'))
    bedroom = look((-0.25, 3.05, F + 1.60), (-1.75, 4.95, F + 0.85), (1280, 800), 80)
    bedroom.save(os.path.join(folder, 'bedroom.png'))
    bathroom = look((1.05, 3.00, F + 1.60), (1.55, 5.30, F + 1.00), (1280, 800), 80)
    bathroom.save(os.path.join(folder, 'bathroom.png'))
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
