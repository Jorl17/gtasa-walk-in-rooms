"""Dale's Fix-It House in Dillimore: sw_bigburb_02d (attached two-car garage workshop + full L-shaped ranch home).

A 1992 single-story suburban ranch house where a local handyman repairs radios, televisions, toasters, lamps, and fans
out of his garage workshop. Five furnished, lived-in rooms + utility/laundry nook:
- Garage repair workshop (floor G = -2.32, 3-step stair up to hall landing) with inside paneled roll-up door and tracks,
  main butcher-block workbench with pegboard, vise, soldering station, and open radio, center project table with broken
  box fan and toaster, rear hardware/parts bay, rolling tool chest, wash basin, chalkboard repair queue, shop lights.
- Living room with entry mat & coat hooks, walnut-and-denim seating facing an old wood-grain TV (with its back panel
  unscrewed beside a screwdriver -- the one small joke), coffee table, repair-manuals bookcase, woven rug, framed views.
- Dining area by the backyard deck window with oak table & 4 chairs, sideboard, landline phone, and August 1992 calendar.
- Kitchen with sink under the rear window, cooker, fridge, coffee counter, retro cream-and-sage checked vinyl tile.
- Utility/laundry nook with washer & dryer, work-clothes rack, muddy boots, and cleaning shelves.
- Bathroom with tub, sink/tap, real mirror, toilet, ceramic teal-white tiles, and closed blind.
- Bedroom with double bed, nightstands, lamps, dresser, wardrobe, woven rug, and drapes.

All 9 painted windows and both exterior doors are real, cut cleanly from sw_bigburb_02d, and fitted with frames & glass.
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

p = Place('FixerDillimore', 'sw_bigburb_02d', (769, -559), 101720, shared=True)
B = p.building
p.move('elmtreegrn_hism', (758.0, -560.0), (-0.4, 0, 0))  # its leaves reach into the living room
def local(*q):
    return p.world(q)[0]


# ---------------------------------------------------------------------------------------------------- geometry
# Local frame of sw_bigburb_02d (rotated 180 deg in world: local +x = world west, local -y = world north/street).
F, G, H = -1.64, -2.32, 0.96          # house floor (2 cm above decks), garage floor (2 cm above driveway), ceiling
# Outer building wall planes
OX_E, OX_M, OX_W = -6.798, 1.306, 6.034
OY_N, OY_LM, OY_S = -1.732, 5.268, 15.268
# Interior faces of outer walls (real ~18 cm wall thickness)
X_E, X_M, X_ML, X_W = -6.62, 1.13, 1.31, 5.85
Y_N, Y_LM, Y_S = -1.55, 5.09, 15.09
# Interior partition lines
Y_GH = 3.65       # garage / hall wall (x = -2.20 .. 1.13)
X_GH = -2.20      # east wall of hall landing (y = 3.65 .. 5.09)
X_PART = -2.81    # splits dining/kitchen from utility/bath/bedroom (between the two south windows!)
Y_UB = 7.20       # utility / bathroom wall
Y_BB = 10.40      # bathroom / bedroom wall

# Exact painted doors (sw_door13: 1.062 x 1.973 m) -> fitted with panel_low (0.95 x 1.92 m)
D_FRONT_RAW = (2.065, 3.127, -1.659, 0.314)
D_FRONT_C = (D_FRONT_RAW[0] + D_FRONT_RAW[1]) / 2      # 2.596
D_FRONT = (D_FRONT_C - 0.475, D_FRONT_C + 0.475, F, F + 1.92)

D_BACK_RAW = (11.026, 12.088, -1.659, 0.314)
D_BACK_C = (D_BACK_RAW[0] + D_BACK_RAW[1]) / 2         # 11.557
D_BACK = (D_BACK_C - 0.475, D_BACK_C + 0.475, F, F + 1.92)

# Garage door (kept CLOSED on exterior to match sw_bigburb_02d; finished on interior with panels & tracks)
G_DOOR = (-6.054, 0.724, -2.337, 0.266)
Y_N_GAR = -1.44    # interior front face of garage wall, cleanly behind ws_garagedoor3_white at y = -1.532

# All 9 exact painted windows (sw_wind10: SILL = -0.922, HEAD = 0.314)
SILL, HEAD = -0.922, 0.314
# (axis, plane_outer, plane_inner, pane_at, inward_sign, u0, u1, drapes)
WINDOWS = [
    (1, OY_N,  Y_N,  -1.66,  1,  3.597,  5.478, 'open'),   # 1 front porch living room
    (0, OX_W,  X_W,   5.96, -1,  0.794,  2.771, 'open'),   # 2 west living room
    (0, OX_E,  X_E,  -6.73,  1, -0.121,  1.856, None),     # 3 east garage workshop
    (0, OX_M,  X_M,   1.24, -1,  6.869,  8.846, 'open'),   # 4 west dining room (deck)
    (1, OY_S,  Y_S,  15.20, -1, -2.211, -1.359, 'blind'),  # 5 south kitchen over sink
    (0, OX_M,  X_M,   1.24, -1, 12.558, 14.439, 'blind'),  # 6 west kitchen (deck)
    (0, OX_E,  X_E,  -6.73,  1,  8.365,  9.227, 'closed'), # 7 east bathroom (frosted blind)
    (1, OY_S,  Y_S,  15.20, -1, -4.257, -3.405, 'open'),   # 8 south bedroom
    (0, OX_E,  X_E,  -6.73,  1, 11.690, 13.666, 'open'),   # 9 east bedroom
]

# Interior doorway openings
GAR_OPEN = (-1.80, -0.70, F, F + 2.15)          # open cased doorway at top of garage stairs (y = Y_GH)
UTIL_OPEN = (5.55, 6.65, F, F + 2.10)           # open cased doorway to utility/laundry (x = X_PART)
BATH_DOOR = (7.60, 8.55, F, F + 1.92)           # panel_low door (x = X_PART)
BED_DOOR = (10.75, 11.70, F, F + 1.92)          # panel_low door (x = X_PART)
HALL_ARCH = (3.65, 5.09, F, F + 2.28)           # wide open arch living room <-> hall (x = X_M..X_ML)

# ---------------------------------------------------------------------------------------------------- textures
for _tname in ('ah_wpaper13', 'cj_floral', 'concretenewb256', 'whiteceil_int'):
    p.texture(_tname, like=(sets.TEXTURES[_tname], _tname))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# Palette: masculine 1992 ranch fixer-upper (slate denim, sage olive, walnut wood, oatmeal cream, charcoal steel)
CREAM = (238, 231, 212)
OAT = (232, 224, 206)
INK = (34, 34, 36)
DENIM = (72, 98, 116)
DENIM_DARK = (48, 66, 80)
SAGE = (104, 122, 94)
OCHRE = (182, 136, 78)
RUST = (154, 72, 52)
WALNUT = (96, 68, 44)
WHITE_TRIM = (234, 230, 220)
STEEL = sets.STEEL
WOOD = sets.WOOD
DARK = sets.DARK

# Warm oatmeal plaster
pl_arr = np.random.RandomState(101).normal(234, 3.5, (64, 64, 1)).repeat(3, 2)
PLASTER_T = p.texture('fx_plaster', Image.fromarray(np.clip(pl_arr, 0, 255).astype(np.uint8)), plain=True)

# Walnut hardwood floor planks
rng = np.random.RandomState(102)
wood_arr = np.zeros((128, 128, 3), float)
wood_arr[:, :] = (146, 108, 70)
for y0 in range(0, 128, 16):
    shade = rng.uniform(-12, 12)
    wood_arr[y0:y0 + 16, :] += shade
    wood_arr[y0:y0 + 1, :] -= 34
    joint = int(rng.randint(16, 112))
    wood_arr[y0:y0 + 16, joint:joint + 1] -= 28
wood_arr += rng.normal(0, 4, (128, 128, 1))
PLANK_T = p.texture('fx_plank', Image.fromarray(np.clip(wood_arr, 0, 255).astype(np.uint8)), plain=True)

# Retro sage & cream checkerboard vinyl tile (kitchen / dining)
kt = Image.new('RGB', (128, 128), (222, 218, 202))
dk = ImageDraw.Draw(kt)
dk.rectangle((0, 0, 63, 63), fill=(122, 138, 116))
dk.rectangle((64, 64, 127, 127), fill=(122, 138, 116))
for g in (0, 63, 64, 127):
    dk.line((0, g, 127, g), fill=(168, 166, 154))
    dk.line((g, 0, g, 127), fill=(168, 166, 154))
kt_arr = np.asarray(kt, float) + np.random.RandomState(103).normal(0, 4, (128, 128, 1))
KTILE_T = p.texture('fx_tile_k', Image.fromarray(np.clip(kt_arr, 0, 255).astype(np.uint8)), plain=True)

# Pale blue-grey bathroom & laundry ceramic tile
bt = Image.new('RGB', (128, 128), (196, 208, 212))
db = ImageDraw.Draw(bt)
for g in range(0, 128, 32):
    db.line((0, g, 127, g), fill=(154, 166, 172), width=2)
    db.line((g, 0, g, 127), fill=(154, 166, 172), width=2)
bt_arr = np.asarray(bt, float) + np.random.RandomState(104).normal(0, 3, (128, 128, 1))
BTILE_T = p.texture('fx_tile_b', Image.fromarray(np.clip(bt_arr, 0, 255).astype(np.uint8)), plain=True)

# Sealed garage concrete with expansion lines and light oil wear
cr = np.random.RandomState(105)
conc_arr = cr.normal(136, 7, (128, 128, 1)).repeat(3, 2)
conc_arr[:, :, 2] += 4
for g in (0, 64):
    conc_arr[g:g + 1, :, :] -= 28
    conc_arr[:, g:g + 1, :] -= 28
CONC_T = p.texture('fx_conc', Image.fromarray(np.clip(conc_arr, 0, 255).astype(np.uint8)), plain=True)

# Painted grey cinderblock for garage walls
cb = Image.new('RGB', (128, 128), (172, 174, 172))
dcb = ImageDraw.Draw(cb)
cb_rng = np.random.RandomState(106)
for row in range(8):
    y0 = row * 16
    off = 16 if row % 2 else 0
    for col in range(-1, 5):
        x0 = col * 32 + off
        c = int(190 + cb_rng.randint(-8, 8))
        dcb.rectangle((x0 + 1, y0 + 1, x0 + 30, y0 + 14), fill=(c, c + 1, c - 1))
cb_arr = np.asarray(cb, float) + cb_rng.normal(0, 4, (128, 128, 1))
CINDER_T = p.texture('fx_cinder', Image.fromarray(np.clip(cb_arr, 0, 255).astype(np.uint8)), plain=True)

# Brown masonite pegboard above garage workbench
peg = Image.new('RGB', (128, 128), (162, 124, 86))
dp = ImageDraw.Draw(peg)
for y in range(8, 128, 16):
    for x in range(8, 128, 16):
        dp.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(62, 44, 28))
PEG_T = p.texture('fx_peg', peg, plain=True)

# Vertical beadboard wainscot (white base, tinted by vertex colour per room!)
wb_arr = np.full((64, 64, 3), 232.0)
for x in range(0, 64, 8):
    wb_arr[:, x:x + 1] -= 30
wb_arr += np.random.RandomState(107).normal(0, 3, (64, 64, 1))
WAIN_T = p.texture('fx_wain', Image.fromarray(np.clip(wb_arr, 0, 255).astype(np.uint8)), plain=True)

# Woven geometric rug (denim blue, terracotta, cream, ochre -- unmistakably a rug, NOT dirt!)
rug = Image.new('RGB', (256, 256), (68, 96, 114))
dr = ImageDraw.Draw(rug)
dr.rectangle((10, 10, 245, 245), outline=CREAM, width=10)
dr.rectangle((26, 26, 229, 229), outline=RUST, width=10)
dr.rectangle((42, 42, 213, 213), outline=OCHRE, width=6)
dr.rectangle((56, 56, 199, 199), fill=(84, 110, 124))
for r, col in ((56, CREAM), (42, RUST), (28, OCHRE), (14, CREAM)):
    dr.polygon([(128, 128 - r), (128 + r, 128), (128, 128 + r), (128 - r, 128)], fill=col)
for gx in (76, 180):
    for gy in (76, 180):
        dr.polygon([(gx, gy - 14), (gx + 14, gy), (gx, gy + 14), (gx - 14, gy)], fill=CREAM)
rug_arr = np.asarray(rug, float) + np.random.RandomState(108).normal(0, 5, (256, 256, 1))
RUG_T = p.texture('fx_rug', Image.fromarray(np.clip(rug_arr, 0, 255).astype(np.uint8)))

# Ribbed doormat
mat = Image.new('RGB', (64, 64), (58, 66, 72))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(36, 42, 48))
MAT_T = p.texture('fx_mat', mat, plain=True)

# Garage door interior panels
gd = Image.new('RGB', (256, 256), (222, 222, 216))
dgd = ImageDraw.Draw(gd)
for ry in range(0, 256, 64):
    dgd.rectangle((0, ry, 255, ry + 4), fill=(154, 156, 152))
    for rx in (12, 72, 132, 192):
        dgd.rectangle((rx, ry + 14, rx + 50, ry + 52), outline=(182, 184, 180), width=3)
GAR_T = p.texture('fx_gar_door', gd)

# Workshop repair queue chalkboard
jb = Image.new('RGB', (512, 256), (34, 42, 38))
djb = ImageDraw.Draw(jb)
djb.rectangle((6, 6, 505, 249), outline=(126, 90, 56), width=8)
djb.text((256, 36), 'REPAIR QUEUE', font=font(28, 'georgiab'), fill=(236, 210, 128), anchor='mm')
djb.line((40, 56, 472, 56), fill=(236, 210, 128), width=2)
jobs = [
    ('Marge - Toaster cord', 'DONE'),
    ('Earl - AM/FM radio', 'OPEN'),
    ('Mrs. G - Floor lamp', 'PART'),
    ('Hank - Box fan switch', 'NEXT'),
]
for i, (what, st) in enumerate(jobs):
    y = 84 + i * 32
    djb.text((48, y), what, font=font(21, 'arialbd'), fill=(236, 236, 226), anchor='lm')
    djb.text((464, y), st, font=font(19, 'arialbd'), fill=(150, 218, 146) if st == 'DONE' else (238, 194, 112), anchor='rm')
djb.text((256, 222), 'Parts up front. Unplug before poking around.', font=font(15, 'arial'), fill=(196, 210, 198), anchor='mm')
JOB_T = p.texture('fx_jobboard', jb)

# Shop safety / rules poster
sp = Image.new('RGB', (256, 256), (236, 230, 212))
dsp = ImageDraw.Draw(sp)
dsp.rectangle((6, 6, 249, 249), outline=DENIM_DARK, width=6)
dsp.rectangle((12, 12, 243, 56), fill=RUST)
dsp.text((128, 34), 'SHOP RULES', font=font(24, 'arialbd'), fill=CREAM, anchor='mm')
for i, line in enumerate(('1. UNPLUG FIRST', '2. PUT TOOLS BACK', '3. NO CREDIT', '4. COFFEE OFF BENCH', '5. IF IT WORKS,', '   STOP FIXING IT')):
    dsp.text((22, 80 + i * 27), line, font=font(18, 'arialbd'), fill=INK, anchor='lm')
RULES_T = p.texture('fx_rules', sp)

# August 1992 wall calendar
cal = Image.new('RGB', (256, 256), (242, 238, 226))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 74), fill=DENIM)
dc.text((128, 30), 'DILLIMORE', font=font(24, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 56), 'AUGUST 1992', font=font(18, 'arialbd'), fill=(236, 210, 128), anchor='mm')
for i, ch in enumerate(('S', 'M', 'T', 'W', 'T', 'F', 'S')):
    dc.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=RUST if i == 0 else DENIM, anchor='mm')
dc.line((10, 105, 246, 105), fill=(180, 174, 162), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 19:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=RUST, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=WALNUT, width=4)
CAL_T = p.texture('fx_calendar', cal)

# Exterior house number plate (private home, small & neat)
num = Image.new('RGB', (128, 64), DENIM_DARK)
dn = ImageDraw.Draw(num)
dn.rectangle((3, 3, 124, 60), outline=CREAM, width=3)
dn.text((64, 33), '214', font=font(36, 'georgiab'), fill=CREAM, anchor='mm')
NUM_T = p.texture('fx_num', num)

# ---------------------------------------------------------------------------------------------------- shell & walls
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, low_z=F, high_z=H, upper=PLASTER_T, upper_col=(244, 238, 224),
         wain=None, wain_col=DENIM, wain_h=0.98, trim_col=WHITE_TRIM, holes=(), skirt=True, tile_sz=1.1):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    holes = [h for h in holes if h[0] >= a0 - 1e-4 and h[1] <= a1 + 1e-4]
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    bands = []
    if wain:
        wz = low_z + wain_h
        bands.append((low_z, wz, wain, 1.0, wain_col))
        bands.append((wz, high_z, upper, tile_sz, upper_col))
    else:
        bands.append((low_z, high_z, upper, tile_sz, upper_col))
    for bz0, bz1, tex, tsz, col in bands:
        for u0, u1 in zip(cuts, cuts[1:]):
            gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
            z = bz0
            for g0, g1 in gaps + [(bz1, bz1)]:
                z1 = min(g0, bz1)
                if z1 - z > 0.005:
                    pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                    m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, tex, col, tsz)
                z = max(z, g1)
    # Skirting, cornice, and optional dado rail
    rails = []
    if skirt:
        rails.append((low_z, low_z + 0.10, trim_col, 0.02))
    rails.append((high_z - 0.07, high_z, (226, 222, 212), 0.022))
    if wain:
        rails.append((low_z + wain_h - 0.025, low_z + wain_h + 0.025, WALNUT, 0.026))
    for z0, z1, col, thick in rails:
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PLASTER_T, col)


def part_wall(axis, at, a0, a1, thick=0.14, low_z=F, high_z=H,
              face_neg=None, face_pos=None, holes=()):
    """A two-sided interior partition wall with solid collision and clean door jambs."""
    half = thick / 2
    fn = face_neg or {}
    fp = face_pos or {}
    wall(axis, at - half, a0, a1, -1, low_z, high_z, holes=holes, **fn)
    wall(axis, at + half, a0, a1,  1, low_z, high_z, holes=holes, **fp)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = low_z
        for g0, g1 in gaps + [(high_z, high_z)]:
            if g0 - z > 0.005:
                low, high = ((at - half, u0, z), (at + half, u1, g0)) if axis == 0 else ((u0, at - half, z), (u1, at + half, g0))
                m.solid(low, high)
            z = max(z, g1)
    # Clean wood door/opening jambs & casings
    for h0, h1, hz0, hz1 in holes:
        for edge in (h0, h1):
            low, high = ((at - half - 0.015, edge - 0.035, hz0), (at + half + 0.015, edge + 0.035, hz1 + 0.035)) if axis == 0 \
                else ((edge - 0.035, at - half - 0.015, hz0), (edge + 0.035, at + half + 0.015, hz1 + 0.035))
            # Keep edge strictly inside the solid wall so opening stays full width
            if edge == h0:
                if axis == 0:
                    low, high = (at - half, h0 - 0.03, hz0), (at + half, h0, hz1)
                else:
                    low, high = (h0 - 0.03, at - half, hz0), (h0, at + half, hz1)
            else:
                if axis == 0:
                    low, high = (at - half, h1, hz0), (at + half, h1 + 0.03, hz1)
                else:
                    low, high = (h1, at - half, hz0), (h1 + 0.03, at + half, hz1)
            m.box(low, high, PLASTER_T, WHITE_TRIM)
        low, high = ((at - half, h0 - 0.03, hz1), (at + half, h1 + 0.03, hz1 + 0.04)) if axis == 0 \
            else ((h0 - 0.03, at - half, hz1), (h1 + 0.03, at + half, hz1 + 0.04))
        m.box(low, high, PLASTER_T, WHITE_TRIM)


def solid_outer(axis, at, a0, a1, out, low_z=F, high_z=H, holes=()):
    holes = [h for h in holes if h[0] >= a0 - 1e-4 and h[1] <= a1 + 1e-4]
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = low_z
        for g0, g1 in gaps + [(high_z, high_z)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.08 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# --- Floors & Ceilings ---
# Garage floor (G = -2.32): main bay + rear alcove behind hall landing
flat(X_E, Y_N_GAR, X_M, Y_GH, G, True, CONC_T, 1.4)
flat(X_E, Y_GH, X_GH, Y_LM, G, True, CONC_T, 1.4)
m.solid((X_E - 0.16, Y_N_GAR - 0.12, G - 0.14), (X_M + 0.06, Y_GH, G))
m.solid((X_E - 0.16, Y_GH, G - 0.14), (X_GH, Y_LM, G))

# Living room & hall landing floor (walnut plank, F = -1.64)
flat(X_M, Y_N, X_W, Y_LM, F, True, PLANK_T, 1.1)
flat(X_GH, Y_GH, X_M, Y_LM, F, True, PLANK_T, 1.1)
# Front porch doorway threshold extended to outer plane
flat(D_FRONT_RAW[0], OY_N, D_FRONT_RAW[1], Y_N, F, True, PLANK_T, 1.1)
m.solid((X_M, Y_N - 0.16, F - 0.14), (X_W + 0.16, Y_LM + 0.16, F))
m.solid((X_GH, Y_GH, F - 0.14), (X_M, Y_LM + 0.06, F))

# Dining & kitchen floor (retro sage/cream vinyl check, F = -1.64)
flat(X_PART, Y_LM, X_M, Y_S, F, True, KTILE_T, 0.90)
# Back deck doorway threshold extended to outer plane
flat(X_M, D_BACK_RAW[0], OX_M, D_BACK_RAW[1], F, True, KTILE_T, 0.90)
m.solid((X_PART, Y_LM, F - 0.14), (X_M + 0.16, Y_S + 0.16, F))

# Utility & Bathroom floor (pale blue-grey ceramic tile, F = -1.64)
flat(X_E, Y_LM, X_PART, Y_BB, F, True, BTILE_T, 0.85)
m.solid((X_E - 0.16, Y_LM, F - 0.14), (X_PART, Y_BB, F))

# Bedroom floor (walnut plank, F = -1.64)
flat(X_E, Y_BB, X_PART, Y_S, F, True, PLANK_T, 1.1)
m.solid((X_E - 0.16, Y_BB, F - 0.14), (X_PART, Y_S + 0.16, F))

# Ceilings: bare concrete with ribs/duct/pipes in garage, exposed timber beams in living room, smooth plaster elsewhere.
flat(X_E, Y_GH, X_GH, Y_LM, H, False, 'concretenewb256', 2.4, light=1.02, colour=(216, 218, 214))
flat(X_GH, Y_GH, X_M, Y_LM, H, False, 'whiteceil_int', 2.0, light=1.08, colour=(242, 238, 228))
flat(X_E, Y_LM, X_M, Y_S, H, False, 'whiteceil_int', 2.0, light=1.08, colour=(242, 238, 228))

# --- Outer Walls ---
def win_holes(axis, plane_outer):
    return [(u0, u1, SILL, HEAD) for a, po, _, _, _, u0, u1, _ in WINDOWS if a == axis and abs(po - plane_outer) < 0.02]


# Garage outer walls (floor G = -2.32)
gar_e_holes = [(u0, u1, SILL, HEAD) for a, po, _, _, _, u0, u1, _ in WINDOWS if a == 0 and abs(po - OX_E) < 0.02 and u1 < Y_LM]
wall(0, X_E, Y_N_GAR, Y_LM, 1, low_z=G, upper=CINDER_T, upper_col=(218, 220, 218), tile_sz=1.1, holes=gar_e_holes)
solid_outer(0, X_E, Y_N_GAR, Y_LM, -1, low_z=G, holes=gar_e_holes)
# Garage front wall right behind the intact closed exterior white roll-up garage door
gar_n_holes = [(G_DOOR[0], G_DOOR[1], G, G_DOOR[3])]
wall(1, Y_N_GAR, X_E, X_M, 1, low_z=G, upper=CINDER_T, upper_col=(218, 220, 218), tile_sz=1.1, holes=gar_n_holes)
solid_outer(1, Y_N_GAR, X_E, X_M, -1, low_z=G)  # solid closed garage door!

# Living room outer walls (full-height warm striped wallpaper)
liv_n_holes = [(D_FRONT[0], D_FRONT[1], D_FRONT[2], D_FRONT[3])] + win_holes(1, OY_N)
wall(1, Y_N, X_ML, X_W, 1, upper='ah_wpaper13', upper_col=(238, 232, 218), tile_sz=1.4, holes=liv_n_holes)
solid_outer(1, Y_N, X_ML, X_W, -1, holes=liv_n_holes)
liv_w_holes = win_holes(0, OX_W)
wall(0, X_W, Y_N, Y_LM, -1, upper='ah_wpaper13', upper_col=(238, 232, 218), tile_sz=1.4, holes=liv_w_holes)
solid_outer(0, X_W, Y_N, Y_LM, 1, holes=liv_w_holes)
wall(1, Y_LM, X_ML, X_W, -1, upper='ah_wpaper13', upper_col=(238, 232, 218), tile_sz=1.4)
solid_outer(1, Y_LM, X_ML, X_W, 1)

# Back wing west wall (dining + kitchen, full-height calm sage-cream plaster)
bw_w_holes = [(D_BACK[0], D_BACK[1], D_BACK[2], D_BACK[3])] + win_holes(0, OX_M)
wall(0, X_M, Y_LM, Y_S, -1, upper=PLASTER_T, upper_col=(228, 232, 220), tile_sz=1.2, holes=bw_w_holes)
solid_outer(0, X_M, Y_LM, Y_S, 1, holes=bw_w_holes)

# Back wing south wall (kitchen window + bedroom window)
bw_s_k = [(u0, u1, SILL, HEAD) for a, po, _, _, _, u0, u1, _ in WINDOWS if a == 1 and abs(po - OY_S) < 0.02 and u0 >= X_PART]
bw_s_b = [(u0, u1, SILL, HEAD) for a, po, _, _, _, u0, u1, _ in WINDOWS if a == 1 and abs(po - OY_S) < 0.02 and u1 <= X_PART]
wall(1, Y_S, X_PART, X_M, -1, upper=PLASTER_T, upper_col=(228, 232, 220), tile_sz=1.2, holes=bw_s_k)
wall(1, Y_S, X_E, X_PART, -1, upper='cj_floral', upper_col=(238, 232, 222), tile_sz=2.6, holes=bw_s_b)
solid_outer(1, Y_S, X_E, X_M, 1, holes=bw_s_k + bw_s_b)

# Back wing east wall (utility & bathroom full-height ceramic tile, bedroom full-height floral wallpaper)
ew_bath = [(u0, u1, SILL, HEAD) for a, po, _, _, _, u0, u1, _ in WINDOWS if a == 0 and abs(po - OX_E) < 0.02 and Y_UB <= u0 <= Y_BB]
ew_bed = [(u0, u1, SILL, HEAD) for a, po, _, _, _, u0, u1, _ in WINDOWS if a == 0 and abs(po - OX_E) < 0.02 and u0 >= Y_BB]
wall(0, X_E, Y_LM, Y_UB, 1, upper=BTILE_T, upper_col=(222, 232, 234), tile_sz=0.85)
wall(0, X_E, Y_UB, Y_BB, 1, upper=BTILE_T, upper_col=(220, 234, 238), tile_sz=0.85, holes=ew_bath)
wall(0, X_E, Y_BB, Y_S, 1, upper='cj_floral', upper_col=(238, 232, 222), tile_sz=2.6, holes=ew_bed)
solid_outer(0, X_E, Y_LM, Y_S, -1, holes=ew_bath + ew_bed)

# --- Interior Partition Walls ---
# Seam wall between Garage (G) and Living Room (F), with wide hall archway at y = 3.65..5.09
wall(0, X_M, Y_N, Y_GH, -1, low_z=G, upper=CINDER_T, upper_col=(216, 218, 216), tile_sz=1.1)
wall(0, X_ML, Y_N, Y_GH, 1, low_z=F, upper='ah_wpaper13', upper_col=(238, 232, 218), tile_sz=1.4)
m.solid((X_M, Y_N, G), (X_ML, Y_GH, H))
# Clean solid corner post closing the archway seam at (X_M..X_ML, Y_GH)
m.box((X_M - 0.02, Y_GH - 0.07, G), (X_ML + 0.02, Y_GH + 0.07, H), PLASTER_T, WHITE_TRIM, solid=True)
# Hall archway header & jambs (x = X_M..X_ML, y = Y_GH..Y_LM)
m.box((X_M, Y_GH, HALL_ARCH[3]), (X_ML, Y_LM, H), PLASTER_T, (240, 234, 222), solid=True)
m.box((X_M, Y_GH - 0.02, F), (X_ML, Y_GH + 0.04, HALL_ARCH[3]), PLASTER_T, WHITE_TRIM)
m.box((X_M, Y_LM - 0.04, F), (X_ML, Y_LM + 0.02, HALL_ARCH[3]), PLASTER_T, WHITE_TRIM)

# Garage / Hall step wall (y = Y_GH, x = X_GH .. X_M)
part_wall(1, Y_GH, X_GH, X_M, thick=0.14, low_z=G, high_z=H,
          face_neg=dict(upper=CINDER_T, upper_col=(216, 218, 216), tile_sz=1.1),
          face_pos=dict(upper='ah_wpaper13', upper_col=(238, 232, 218), tile_sz=1.4),
          holes=[GAR_OPEN])
# Solid foundation skirt & corner posts closing every seam around the raised hall landing (G..F)
m.box((X_GH - 0.07, Y_GH - 0.07, G), (GAR_OPEN[0], Y_GH + 0.07, F), CINDER_T, (186, 188, 186), solid=True)
m.box((GAR_OPEN[1], Y_GH - 0.07, G), (X_M, Y_GH + 0.07, F), CINDER_T, (186, 188, 186), solid=True)
m.box((GAR_OPEN[0], Y_GH - 0.07, G), (GAR_OPEN[1], Y_GH + 0.07, F), CINDER_T, (162, 162, 156), solid=True)
m.box((X_GH - 0.07, Y_GH - 0.07, G), (X_GH + 0.07, Y_GH + 0.07, H), PLASTER_T, WHITE_TRIM, solid=True)
m.box((X_GH - 0.07, Y_LM - 0.07, G), (X_GH + 0.07, Y_LM + 0.07, H), PLASTER_T, WHITE_TRIM, solid=True)

# East wall of raised Hall Landing (x = X_GH, y = Y_GH..Y_LM)
part_wall(0, X_GH, Y_GH, Y_LM, thick=0.14, low_z=G, high_z=H,
          face_neg=dict(upper=CINDER_T, upper_col=(216, 218, 216), tile_sz=1.1),
          face_pos=dict(upper='ah_wpaper13', upper_col=(238, 232, 218), tile_sz=1.4))
# Garage / Utility + Dining insulated back wall (y = Y_LM, continuous X_E..X_GH with no overlap!)
part_wall(1, Y_LM, X_E, X_PART, thick=0.14, low_z=G, high_z=H,
          face_neg=dict(upper=CINDER_T, upper_col=(216, 218, 216), tile_sz=1.1),
          face_pos=dict(upper=BTILE_T, upper_col=(222, 232, 234), tile_sz=0.85))
part_wall(1, Y_LM, X_PART, X_GH, thick=0.14, low_z=G, high_z=H,
          face_neg=dict(upper=CINDER_T, upper_col=(216, 218, 216), tile_sz=1.1),
          face_pos=dict(upper=PLASTER_T, upper_col=(228, 232, 220), tile_sz=1.2))
# Solid vertical foundation strip closing the sub-floor seam directly under the open hall-to-dining beam
m.box((X_GH, Y_LM - 0.07, G), (X_M, Y_LM + 0.07, F), CINDER_T, (186, 188, 186), solid=True)
# Open hall/dining beam at y = Y_LM, x = X_GH..X_M
m.box((X_GH, Y_LM - 0.08, F + 2.24), (X_M, Y_LM + 0.08, H), PLASTER_T, WHITE_TRIM)

# East wing partition wall (x = X_PART, y = Y_LM..Y_S)
part_wall(0, X_PART, Y_LM, Y_UB, thick=0.14,
          face_neg=dict(upper=BTILE_T, upper_col=(222, 232, 234), tile_sz=0.85),
          face_pos=dict(upper=PLASTER_T, upper_col=(228, 232, 220), tile_sz=1.2),
          holes=[UTIL_OPEN])
part_wall(0, X_PART, Y_UB, Y_BB, thick=0.14,
          face_neg=dict(upper=BTILE_T, upper_col=(220, 234, 238), tile_sz=0.85),
          face_pos=dict(upper=PLASTER_T, upper_col=(228, 232, 220), tile_sz=1.2),
          holes=[BATH_DOOR])
part_wall(0, X_PART, Y_BB, Y_S, thick=0.14,
          face_neg=dict(upper='cj_floral', upper_col=(238, 232, 222), tile_sz=2.6),
          face_pos=dict(upper=PLASTER_T, upper_col=(228, 232, 220), tile_sz=1.2),
          holes=[BED_DOOR])

# Utility / Bathroom & Bathroom / Bedroom dividing walls
part_wall(1, Y_UB, X_E, X_PART, thick=0.12,
          face_neg=dict(upper=BTILE_T, upper_col=(222, 232, 234), tile_sz=0.85),
          face_pos=dict(upper=BTILE_T, upper_col=(220, 234, 238), tile_sz=0.85))
part_wall(1, Y_BB, X_E, X_PART, thick=0.12,
          face_neg=dict(upper=BTILE_T, upper_col=(220, 234, 238), tile_sz=0.85),
          face_pos=dict(upper='cj_floral', upper_col=(238, 232, 222), tile_sz=2.6))

# --- 3 solid garage steps (y = 2.72..3.62, x = -1.80..-0.70, rise 0.17 m each) + steel handrail ---
for i in range(3):
    ty0 = 2.72 + i * 0.30
    tz = G + (i + 1) * 0.17
    m.box((GAR_OPEN[0], ty0, G), (GAR_OPEN[1], 3.65, tz), PLASTER_T, (158, 156, 150), solid=True)
    m.box((GAR_OPEN[0] - 0.02, ty0 - 0.015, tz - 0.03), (GAR_OPEN[1] + 0.02, ty0 + 0.30, tz + 0.005), PLANK_T, (176, 138, 96))
# Steel stair handrail on the right (+x) side so it's unmistakable
m.rod((GAR_OPEN[1] - 0.03, 2.76, G), (GAR_OPEN[1] - 0.03, 2.76, G + 0.90), 0.022, STEEL, (58, 62, 66), sides=8)
m.rod((GAR_OPEN[1] - 0.03, 3.55, F), (GAR_OPEN[1] - 0.03, 3.55, F + 0.88), 0.022, STEEL, (58, 62, 66), sides=8)
m.rod((GAR_OPEN[1] - 0.03, 2.76, G + 0.90), (GAR_OPEN[1] - 0.03, 3.55, F + 0.88), 0.024, STEEL, (58, 62, 66), sides=8)
m.make()

# Distinctive ceilings from the kit: concrete with ribs, duct & pipes in garage; timber beams in living room.
sets.ceiling(p, (X_E, Y_N_GAR), (X_M, Y_GH), H, style='concrete', colour=(216, 218, 214), seed=301)
sets.ceiling(p, (X_M, Y_N), (X_W, Y_LM), H, style='beams', seed=303)

# ---------------------------------------------------------------------------------------------------- windows, blinds, garage door & house doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)

for axis, po, pi, pane_at, inward, u0, u1, drapes in WINDOWS:
    def wbox(a0, a1, z0, z1, deep=0.03, at=pane_at, col=WHITE_TRIM):
        low, high = [0, 0, z0], [0, 0, z1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = a0, a1
        frames.mesh.box(low, high, PLASTER_T, col)

    wbox(u0, u1, SILL, SILL + 0.04)
    wbox(u0, u1, HEAD - 0.04, HEAD)
    wbox(u0, u0 + 0.04, SILL, HEAD)
    wbox(u1 - 0.04, u1, SILL, HEAD)
    mid_z = (SILL + HEAD) / 2
    wbox(u0, u1, mid_z - 0.015, mid_z + 0.015, deep=0.022)
    if u1 - u0 > 1.3:
        mid_u = (u0 + u1) / 2
        wbox(mid_u - 0.02, mid_u + 0.02, SILL, HEAD, deep=0.026)

    # Clear glass
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(u0, SILL), pt(u1, SILL), pt(u1, HEAD), pt(u0, HEAD)]
    normal = (inward, 0, 0) if axis == 0 else (0, inward, 0)
    glass.mesh.face(q, normal, 'a51_glass', (212, 224, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, SILL], [0, 0, HEAD]
    low[axis], high[axis] = pane_at - 0.015, pane_at + 0.015
    low[1 - axis], high[1 - axis] = u0, u1
    glass.mesh.solid(low, high)

    # Interior wood windowsill
    low, high = [0, 0, SILL - 0.035], [0, 0, SILL + 0.005]
    low[axis], high[axis] = sorted((pi, pi + 0.055 * inward))
    low[1 - axis], high[1 - axis] = u0 - 0.04, u1 + 0.04
    frames.mesh.box(low, high, PLANK_T, (204, 174, 134))

    # Fitted blinds or curtain valances/panels
    if drapes == 'open':
        rod_at = pi + 0.075 * inward
        low, high = [0, 0, HEAD + 0.05], [0, 0, HEAD + 0.08]
        low[axis], high[axis] = rod_at - 0.015, rod_at + 0.015
        low[1 - axis], high[1 - axis] = u0 - 0.16, u1 + 0.16
        frames.mesh.box(low, high, PLASTER_T, WALNUT)
        pw = min(0.24, (u1 - u0) * 0.22)
        c_col = (104, 128, 142) if pi > 10 or po == OY_N or po == OX_W else (126, 138, 114)
        for sa, sb in ((u0 - 0.10, u0 + pw), (u1 - pw, u1 + 0.10)):
            low, high = [0, 0, SILL - 0.06], [0, 0, HEAD + 0.06]
            low[axis], high[axis] = sorted((rod_at - 0.02, rod_at + 0.02))
            low[1 - axis], high[1 - axis] = sa, sb
            frames.mesh.box(low, high, WAIN_T, c_col)
    elif drapes in ('blind', 'closed'):
        bl_at = pi + 0.025 * inward
        drop = (HEAD - SILL) * (0.94 if drapes == 'closed' else 0.42)
        top_z = HEAD - 0.02
        bot_z = top_z - drop
        for sz in np.arange(bot_z, top_z, 0.095):
            low, high = [0, 0, sz], [0, 0, sz + 0.048]
            low[axis], high[axis] = bl_at - 0.015, bl_at + 0.015
            low[1 - axis], high[1 - axis] = u0 + 0.02, u1 - 0.02
            frames.mesh.box(low, high, PLASTER_T, (232, 228, 218))

# Interior door jamb fills for the 2 exterior doors (extend 2 cm past raw edge & below F so zero corner slit shows)
frames.mesh.box((D_FRONT_RAW[0] - 0.02, OY_N - 0.01, F - 0.04), (D_FRONT[0], Y_N + 0.02, D_FRONT_RAW[3] + 0.02), PLASTER_T, WHITE_TRIM, solid=True)
frames.mesh.box((D_FRONT[1], OY_N - 0.01, F - 0.04), (D_FRONT_RAW[1] + 0.02, Y_N + 0.02, D_FRONT_RAW[3] + 0.02), PLASTER_T, WHITE_TRIM, solid=True)
frames.mesh.box((D_FRONT[0], OY_N - 0.01, D_FRONT[3]), (D_FRONT[1], Y_N + 0.02, D_FRONT_RAW[3] + 0.02), PLASTER_T, WHITE_TRIM, solid=True)

frames.mesh.box((X_M - 0.02, D_BACK_RAW[0] - 0.02, F - 0.04), (OX_M + 0.01, D_BACK[0], D_BACK_RAW[3] + 0.02), PLASTER_T, WHITE_TRIM, solid=True)
frames.mesh.box((X_M - 0.02, D_BACK[1], F - 0.04), (OX_M + 0.01, D_BACK_RAW[1] + 0.02, D_BACK_RAW[3] + 0.02), PLASTER_T, WHITE_TRIM, solid=True)
frames.mesh.box((X_M - 0.02, D_BACK[0], D_BACK[3]), (OX_M + 0.01, D_BACK[1], D_BACK_RAW[3] + 0.02), PLASTER_T, WHITE_TRIM, solid=True)

# Inside of the white roll-up garage door (panels, tracks, overhead rails, torsion spring bar, pull rope)
frames.mesh.face([(G_DOOR[0], Y_N_GAR + 0.025, G), (G_DOOR[1], Y_N_GAR + 0.025, G),
                  (G_DOOR[1], Y_N_GAR + 0.025, G_DOOR[3]), (G_DOOR[0], Y_N_GAR + 0.025, G_DOOR[3])],
                 (0, 1, 0), GAR_T, (242, 242, 238), fit=True)
for tx in (G_DOOR[0] + 0.03, G_DOOR[1] - 0.03):
    frames.mesh.box((tx - 0.03, Y_N_GAR + 0.025, G), (tx + 0.03, Y_N_GAR + 0.105, G_DOOR[3] + 0.12), STEEL, (124, 128, 132))
    frames.mesh.box((tx - 0.03, Y_N_GAR + 0.105, G_DOOR[3] + 0.08), (tx + 0.03, Y_N_GAR + 2.40, G_DOOR[3] + 0.14), STEEL, (124, 128, 132))
    frames.mesh.box((tx - 0.02, Y_N_GAR + 2.34, G_DOOR[3] + 0.14), (tx + 0.02, Y_N_GAR + 2.38, H), STEEL, (112, 116, 120))
# Torsion spring bar & pull rope
g_cx = (G_DOOR[0] + G_DOOR[1]) / 2
frames.mesh.rod((G_DOOR[0] + 0.06, Y_N_GAR + 0.12, G_DOOR[3] + 0.18), (G_DOOR[1] - 0.06, Y_N_GAR + 0.12, G_DOOR[3] + 0.18), 0.028, STEEL, (86, 90, 94), sides=8)
frames.mesh.rod((g_cx, Y_N_GAR + 0.16, G + 1.48), (g_cx, Y_N_GAR + 0.16, G + 2.52), 0.009, PLASTER_T, (214, 198, 162), sides=6)
frames.mesh.box((g_cx - 0.06, Y_N_GAR + 0.14, G + 1.44), (g_cx + 0.06, Y_N_GAR + 0.18, G + 1.48), PLANK_T, (186, 146, 98))

# Interior door threshold risers (seal the 1.9 cm step up from the outside deck to F without z-fighting)
frames.mesh.face([(D_FRONT_RAW[0], OY_N, D_FRONT_RAW[2]), (D_FRONT_RAW[1], OY_N, D_FRONT_RAW[2]),
                  (D_FRONT_RAW[1], OY_N, F), (D_FRONT_RAW[0], OY_N, F)], (0, -1, 0), PLANK_T, (152, 114, 76))
frames.mesh.face([(OX_M, D_BACK_RAW[0], D_BACK_RAW[2]), (OX_M, D_BACK_RAW[1], D_BACK_RAW[2]),
                  (OX_M, D_BACK_RAW[1], F), (OX_M, D_BACK_RAW[0], F)], (1, 0, 0), PLANK_T, (152, 114, 76))

frames.mesh.make()
glass.mesh.make(glass=True)

# 4 Real swinging doors (all >= 80 deg both sides on flat floors!)
front_door = p.door('panel_low', (D_FRONT[0], OY_N + 0.10, F), 0)
back_door = p.door('panel_low', (OX_M - 0.10, D_BACK[0], F), 90)
bath_door = p.door('panel_low', (X_PART, BATH_DOOR[0], F), 90)
bed_door = p.door('panel_low', (X_PART, BED_DOOR[0], F), 90)

# Small neat exterior house number plate beside the front door (between door and window, clearly visible from street!)
_nv = np.array([
    [-0.14, -0.015, 1.48], [0.14, -0.015, 1.48], [0.14, -0.015, 1.62], [-0.14, -0.015, 1.62],
    [-0.14, 0.005, 1.48], [0.14, 0.005, 1.48], [0.14, 0.005, 1.62], [-0.14, 0.005, 1.62],
], float)
_nt = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_nmat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_nuv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_nn = np.array([[0, -1, 0]] * 4 + [[0, 1, 0]] * 4, float)
_nday = np.full((8, 4), 255, np.uint8)
_nmats = [dff.material('fx_num', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
          dff.material(PLASTER_T, (*DENIM_DARK, 255), (1.0, 0.0, 1.0))]
p.wall_sign([dff.Part(_nv, _nt, _nmat, _nmats, _nuv, _nn, _nday, _nday)], (3.34, OY_N, F))

# Move backyard elmsparse_hism slightly east/south away from the bedroom wall so zero branches enter the house
p.move('elmsparse_hism', (779.95, -574.32), (1.5, -4.5, 0.0))

# ---------------------------------------------------------------------------------------------------- cut sw_bigburb_02d
parts = []
# Start ROOM_MAIN south of ws_garagedoor3_white (y = -1.532) so the white roll-up garage door stays intact on outside!
ROOM_MAIN = ((X_E - 0.02, -1.50, G + 0.01), (X_M + 0.02, Y_S + 0.02, H + 0.14))
ROOM_WEST = ((X_M - 0.02, Y_N - 0.02, F + 0.01), (X_W + 0.02, Y_LM + 0.02, H + 0.14))

vis_holes = [
    # Cut strictly inside OY_N / OX_M and slightly below -1.659 to remove threshold faces under F without cutting the decks.
    ((D_FRONT_RAW[0], OY_N + 0.002, D_FRONT_RAW[2] - 0.015), (D_FRONT_RAW[1], Y_N + 0.02, D_FRONT_RAW[3])),
    ((X_M - 0.02, D_BACK_RAW[0], D_BACK_RAW[2] - 0.015), (OX_M - 0.002, D_BACK_RAW[1], D_BACK_RAW[3])),
]
col_holes = [
    # Keep bottom ABOVE porch/deck floor (-1.659) and extend only 4 cm outside outer wall so deck floors stay 100% solid!
    ((D_FRONT_RAW[0], OY_N - 0.04, D_FRONT_RAW[2] + 0.01), (D_FRONT_RAW[1], Y_N + 0.04, D_FRONT_RAW[3] + 0.02)),
    ((X_M - 0.04, D_BACK_RAW[0], D_BACK_RAW[2] + 0.01), (OX_M + 0.04, D_BACK_RAW[1], D_BACK_RAW[3] + 0.02)),
]
for axis, po, pi, _, inward, u0, u1, _ in WINDOWS:
    v0, v1 = sorted((po - 0.03 * inward, pi + 0.03 * inward))
    cv0, cv1 = sorted((po - 0.18 * inward, pi + 0.04 * inward))
    if axis == 0:
        vis_holes.append(((v0, u0, SILL), (v1, u1, HEAD)))
        col_holes.append(((cv0, u0, SILL), (cv1, u1, HEAD)))
    else:
        vis_holes.append(((u0, v0, SILL), (u1, v1, HEAD)))
        col_holes.append(((u0, cv0, SILL), (u1, cv1, HEAD)))

for q in B.parts:
    q = cut.part(q, *ROOM_MAIN, **p.in_building(B))
    q = cut.part(q, *ROOM_WEST, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Cut frames matching exterior siding so zero thin wall edge shows inside any hole (omit door bottom faces under F)
def _door_frame(low, high, depth_axis, texture, uv=0.4):
    fr = cut.frame(low, high, depth_axis, texture, uv=uv)
    return dff.Part(fr.v[:12], fr.t[:6], fr.mat[:6], fr.materials, fr.uv[:12], fr.normal[:12], fr.day[:12], fr.night[:12], 'frame')


parts.append(_door_frame((D_FRONT_RAW[0], OY_N, D_FRONT_RAW[2]), (D_FRONT_RAW[1], Y_N, D_FRONT_RAW[3]), 1, 'tanboard1', uv=0.4))
parts.append(_door_frame((X_M, D_BACK_RAW[0], D_BACK_RAW[2]), (OX_M, D_BACK_RAW[1], D_BACK_RAW[3]), 0, 'tanboard1', uv=0.4))
for axis, po, pi, _, inward, u0, u1, _ in WINDOWS:
    v0, v1 = sorted((po, pi))
    tex = 'wallbeigenew256' if (axis == 0 and abs(po - OX_E) < 0.02 and u1 < 5.0) else 'tanboard1'
    if axis == 0:
        parts.append(cut.frame((v0, u0, SILL), (v1, u1, HEAD), 0, tex, uv=0.4))
    else:
        parts.append(cut.frame((u0, v0, SILL), (u1, v1, HEAD), 1, tex, uv=0.4))

solid = cut.collision(B.collision, *ROOM_MAIN, **p.in_building(B))
solid = cut.collision(solid, *ROOM_WEST, **p.in_building(B))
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


def hang(x, y, z, facing, texture, width, height, name, tilt=0.0, frame=WALNUT):
    s = sets.Set(p, 'sign ' + name, (x, y, z), facing, 16)
    a = math.radians(tilt)
    hw, hh = width / 2, height / 2
    if frame:
        s.mesh.box((-hw - 0.025, -0.028, -hh - 0.025), (hw + 0.025, -0.005, hh + 0.025), PLASTER_T, frame)
    q = [(u * math.cos(a) - w * math.sin(a), -0.031, u * math.sin(a) + w * math.cos(a))
         for u, w in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# ==================================================================================================== GARAGE WORKSHOP (G = -2.32)
# 1. Main butcher-block repair workbench along east wall (x = X_E, y = 1.94..4.06, CLEAR of east window & rear shelves!)
wb = sets.Set(p, 'main workbench', (X_E, 3.00, G), 0, 200)
wm = wb.mesh
# Set facing=0: local -y points +x (into room), local +y points -x (into east wall)! So bench lives at y in [-0.72, 0.02].
wm.box((-1.02, -0.68, 0.0), (-0.94, 0.02, 0.86), STEEL, (68, 76, 84))
wm.box((0.94, -0.68, 0.0), (1.02, 0.02, 0.86), STEEL, (68, 76, 84))
wm.box((-0.04, -0.68, 0.0), (0.04, 0.02, 0.86), STEEL, (68, 76, 84))
wm.box((-1.00, -0.64, 0.22), (1.00, -0.04, 0.26), STEEL, (82, 92, 102))          # lower steel shelf
wm.box((-1.06, -0.72, 0.86), (1.06, 0.02, 0.91), PLANK_T, (198, 158, 108))     # thick butcher-block top
# Drawer bank under right half
wm.box((0.16, -0.66, 0.56), (0.92, -0.04, 0.86), STEEL, (148, 48, 44))
for dz in (0.60, 0.69, 0.78):
    wm.box((0.20, -0.68, dz), (0.88, -0.66, dz + 0.065), STEEL, (164, 54, 48))
    wm.box((0.44, -0.70, dz + 0.025), (0.64, -0.68, dz + 0.045), STEEL, (210, 214, 218))
# Big brown pegboard above bench (local z = 1.04..1.98) with tool silhouettes
wm.box((-1.02, -0.025, 1.04), (1.02, 0.01, 1.98), PEG_T, (255, 255, 255))
wm.box((-1.04, -0.035, 1.02), (1.04, 0.01, 1.06), PLANK_T, WALNUT)
wm.box((-1.04, -0.035, 1.96), (1.04, 0.01, 2.00), PLANK_T, WALNUT)
# Hanging wrenches, saw, hammer, screwdrivers on pegboard
for i, wx in enumerate((-0.88, -0.76, -0.64, -0.52, -0.40)):
    wl = 0.16 + i * 0.045
    wm.box((wx - 0.014, -0.045, 1.84 - wl), (wx + 0.014, -0.03, 1.84), STEEL, (198, 202, 206))
wm.box((-0.24, -0.045, 1.62), (0.16, -0.03, 1.72), STEEL, (196, 200, 204))       # hand saw blade
wm.box((0.14, -0.055, 1.60), (0.26, -0.03, 1.78), PLANK_T, (168, 96, 54))        # saw handle
for sx in (0.36, 0.45, 0.54, 0.63):
    wm.box((sx - 0.015, -0.05, 1.74), (sx + 0.015, -0.03, 1.86), PLASTER_T, (196, 68, 52) if sx in (0.36, 0.54) else (228, 186, 64))
    wm.rod((sx, -0.04, 1.56), (sx, -0.04, 1.74), 0.006, STEEL, (200, 204, 208), sides=6)
wm.box((0.72, -0.16, 1.54), (0.98, -0.03, 1.86), STEEL, (74, 94, 114))           # blue parts bin rack
# Heavy blue bench vise on front-left corner
wm.box((-0.94, -0.68, 0.91), (-0.70, -0.50, 1.02), STEEL, (54, 84, 118))
wm.box((-0.94, -0.72, 0.98), (-0.70, -0.66, 1.07), STEEL, (72, 108, 146))
wm.rod((-0.98, -0.72, 0.96), (-0.66, -0.72, 0.96), 0.010, STEEL, (206, 210, 214), sides=6)
# Half-open vintage radio being repaired right in center of bench!
wm.box((-0.24, -0.48, 0.91), (0.20, -0.24, 1.12), PLANK_T, (132, 92, 56))
wm.box((-0.19, -0.49, 0.95), (0.04, -0.48, 1.08), PLASTER_T, (52, 58, 54))       # grille
wm.box((0.08, -0.495, 1.00), (0.16, -0.48, 1.06), PLASTER_T, (236, 224, 186))    # dial face
wm.box((0.26, -0.46, 0.91), (0.56, -0.22, 0.94), STEEL, (82, 86, 88))            # back panel laid beside it
# Multimeter & solder spool
wm.box((0.62, -0.44, 0.91), (0.80, -0.26, 1.02), PLASTER_T, (218, 174, 58))
wm.rod((0.90, -0.24, 0.91), (0.90, -0.24, 1.04), 0.045, STEEL, (202, 206, 210), sides=8)
# Articulated shop lamp
wm.rod((-0.62, -0.14, 0.91), (-0.62, -0.14, 1.24), 0.016, STEEL, (48, 52, 56), sides=6)
wm.rod((-0.62, -0.14, 1.24), (-0.38, -0.34, 1.38), 0.014, STEEL, (48, 52, 56), sides=6)
wm.rod((-0.38, -0.34, 1.38), (-0.38, -0.34, 1.31), 0.085, STEEL, (64, 92, 108), sides=10)
# Lower shelf bins & oil jugs
for bx, col in ((-0.74, (158, 52, 46)), (-0.36, (62, 92, 124)), (0.24, (206, 154, 52)), (0.64, (86, 108, 86))):
    wm.box((bx - 0.14, -0.56, 0.26), (bx + 0.14, -0.14, 0.48), PLASTER_T, col)
wm.solid((-1.06, -0.72, 0), (1.06, 0.02, 0.91))
wb.occupies((-1.06, -0.72, 0), (1.06, 0.02, 2.00))
wm.make()
sets.cup(p, (X_E + 0.42, 2.24, G + 0.91), 0, (238, 232, 218), mug=True, seed=201)

# 2. Center garage project bench (x = -3.65..-1.95, y = 0.05..0.95 -> generous >1.4 m clear aisles all around!)
pb = sets.Set(p, 'project bench', (-2.80, 0.50, G), 90, 202)
pbm = pb.mesh
pbm.box((-0.85, -0.45, 0.80), (0.85, 0.45, 0.85), PLANK_T, (186, 148, 102))
for lx in (-0.76, 0.70):
    for ly in (-0.36, 0.30):
        pbm.box((lx, ly, 0.0), (lx + 0.07, ly + 0.07, 0.80), PLANK_T, (116, 86, 56))
pbm.box((-0.72, -0.32, 0.20), (0.72, 0.32, 0.24), PLANK_T, (164, 128, 86))
# Broken box fan being fixed (grill removed & propped)
pbm.box((-0.58, -0.22, 0.85), (-0.10, -0.04, 1.32), STEEL, (192, 206, 202))
pbm.rod((-0.34, -0.03, 1.08), (-0.34, 0.02, 1.08), 0.16, STEEL, (58, 62, 66), sides=10)
pbm.box((-0.56, 0.08, 0.85), (-0.12, 0.11, 1.24), STEEL, (152, 162, 160))    # grill leaning slightly
# Open red steel toolbox & toaster upside down
pbm.box((0.18, -0.20, 0.85), (0.62, 0.06, 1.04), STEEL, (168, 46, 42))
pbm.box((0.18, -0.22, 1.04), (0.62, -0.18, 1.20), STEEL, (148, 38, 34))       # open lid
pbm.box((0.28, 0.16, 0.85), (0.54, 0.34, 1.01), STEEL, (206, 210, 214))       # chrome toaster
# Work clipboard & shop rags
pbm.box((-0.02, 0.14, 0.85), (0.18, 0.38, 0.865), PLANK_T, (166, 128, 86))
pbm.solid((-0.85, -0.45, 0), (0.85, 0.45, 0.85))
pbm.solid((-0.60, -0.24, 0.85), (0.64, 0.14, 1.32))
pb.occupies((-0.85, -0.45, 0), (0.85, 0.45, 1.35))
pbm.make()
# Workshop folding chair & rolling stool (both face -y/east IN toward their benches!)
prop(1810, -2.80, 1.48, 270, z=G)         # front -y -> facing 270 looks -y (north) at project bench!
prop(1714, X_E + 1.20, 2.90, 180, z=G)    # swivel chair at workbench -> facing 180 looks -x (east) at bench!

# 3. Rear garage parts & hardware bay (x = X_E..X_GH, y = Y_LM facing -y into garage)
sets.shelves(p, (-4.80, Y_LM - 0.07, G), 270, units=2, levels=4, height=1.95,
             goods=('tools', 'paint', 'cleaning'), frame='metalic_64', colour=(96, 108, 118), seed=210)
# Red rolling tool chest next to the shelves (x = -3.05, y = Y_LM - 0.36)
tc = sets.Set(p, 'tool chest', (-3.15, Y_LM - 0.07, G), 270, 212)
tm = tc.mesh
tm.box((-0.44, -0.52, 0.10), (0.44, -0.02, 0.96), STEEL, (162, 42, 38))
tm.box((-0.40, -0.48, 0.96), (0.40, -0.04, 1.38), STEEL, (152, 38, 34))
for dz in (0.18, 0.34, 0.50, 0.66, 0.82, 1.02, 1.14, 1.26):
    tm.box((-0.36, -0.54, dz), (0.36, -0.51, dz + 0.08), STEEL, (176, 48, 42))
    tm.box((-0.14, -0.56, dz + 0.03), (0.14, -0.535, dz + 0.05), STEEL, (214, 218, 222))
for wx in (-0.36, 0.36):
    for wy in (-0.44, -0.10):
        tm.rod((wx, wy, 0.05), (wx, wy + 0.04, 0.05), 0.05, STEEL, (42, 44, 48), sides=8)
tm.solid((-0.44, -0.52, 0), (0.44, 0, 1.40))
tc.occupies((-0.44, -0.52, 0), (0.44, 0, 1.45))
tm.make()

# 4. Garage utility wash basin on west wall (x = X_M, y = 1.25, facing -x into garage)
gsink = sets.Set(p, 'shop sink', (X_M, 1.25, G), 180, 215)
gsm = gsink.mesh
for lx in (-0.30, 0.26):
    for ly in (-0.50, -0.06):
        gsm.box((lx, ly, 0.0), (lx + 0.04, ly + 0.04, 0.62), STEEL, (108, 114, 118))
gsm.box((-0.34, -0.54, 0.62), (0.34, -0.02, 0.88), PLASTER_T, (216, 220, 218))
gsm.box((-0.26, -0.46, 0.84), (0.26, -0.10, 0.89), STEEL, (132, 138, 142))
gsm.solid((-0.34, -0.54, 0), (0.34, 0, 0.88))
gsink.occupies((-0.34, -0.54, 0), (0.34, 0, 1.20))
gsm.make()
sets.tap(p, (X_M - 0.14, 1.25, G + 0.88), 180, seed=216)

# Two wooden crates side-by-side in NE garage corner (no z-clash!)
prop(1271, X_E + 0.46, -0.92, 0, z=G + 0.34)
prop(1271, X_E + 0.46, -0.92, 12, z=G + 1.04)
hang(-0.10, Y_GH - 0.075, G + 1.98, 270, JOB_T, 1.12, 0.56, 'jobboard_wall')
hang(X_M - 0.01, 2.55, G + 1.65, 180, RULES_T, 0.56, 0.56, 'shop_rules')

# Hanging twin-tube fluorescent shop lights in garage (2 big fixtures!)
fl = sets.Set(p, 'shop lights', (0, 0, 0), 270, 220)
fm = fl.mesh
for lx, ly in ((-4.35, 1.15), (-1.45, 1.15), (-4.45, 4.10)):
    fm.box((lx - 0.72, ly - 0.12, 0.34), (lx + 0.72, ly + 0.12, 0.40), STEEL, (186, 192, 196))
    for dy in (-0.055, 0.055):
        fm.rod((lx - 0.66, ly + dy, 0.31), (lx + 0.66, ly + dy, 0.31), 0.018, PLASTER_T, (255, 252, 238), sides=6)
    for dx in (-0.58, 0.58):
        fm.rod((lx + dx, ly, 0.40), (lx + dx, ly, H), 0.006, STEEL, (98, 102, 106), sides=4)
fm.make()

# ==================================================================================================== LIVING ROOM (F = -1.64)
# Entry mat inside front door
mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 230)
mats.mesh.face([(D_FRONT_C - 0.48, Y_N + 0.08, F + 0.006), (D_FRONT_C + 0.48, Y_N + 0.08, F + 0.006),
                (D_FRONT_C + 0.48, Y_N + 0.72, F + 0.006), (D_FRONT_C - 0.48, Y_N + 0.72, F + 0.006)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(X_M - 0.72, D_BACK_C - 0.48, F + 0.006), (X_M - 0.08, D_BACK_C - 0.48, F + 0.006),
                (X_M - 0.08, D_BACK_C + 0.48, F + 0.006), (X_M - 0.72, D_BACK_C + 0.48, F + 0.006)],
               (0, 0, 1), MAT_T, fit=True)
# Woven geometric rug under sofa & coffee table (shifted slightly west for wide 1.15 m walkway from front door to hall!)
mats.mesh.face([(2.35, 1.95, F + 0.005), (5.10, 1.95, F + 0.005),
                (5.10, 4.45, F + 0.005), (2.35, 4.45, F + 0.005)],
               (0, 0, 1), RUG_T, fit=True)
mats.mesh.make()

# Walnut TV stand + wood-grain CRT TV with its BACK PANEL unscrewed & propped beside a screwdriver (the 1 small joke!)
tv = sets.Set(p, 'living tv', (3.85, Y_LM, F), 270, 240)
tvm = tv.mesh
tvm.box((-0.78, -0.44, 0.0), (0.78, -0.02, 0.56), PLANK_T, (116, 82, 52))
tvm.box((-0.74, -0.46, 0.06), (-0.02, -0.43, 0.50), PLANK_T, (132, 94, 60))
tvm.box((0.02, -0.46, 0.06), (0.74, -0.43, 0.50), PLANK_T, (132, 94, 60))
# CRT TV angled slightly so you can see both the screen AND the open rear service panel edge
tvm.box((-0.36, -0.40, 0.56), (0.36, -0.04, 1.08), PLANK_T, (108, 76, 48))
tvm.box((-0.30, -0.415, 0.62), (0.18, -0.39, 1.02), STEEL, (46, 52, 56))     # dark glass tube screen
tvm.box((0.21, -0.415, 0.66), (0.32, -0.39, 0.98), STEEL, (82, 86, 88))      # tuner dials strip
tvm.rod((0.26, -0.425, 0.90), (0.26, -0.40, 0.90), 0.025, STEEL, (192, 196, 200), sides=8)
tvm.rod((0.26, -0.425, 0.80), (0.26, -0.40, 0.80), 0.025, STEEL, (192, 196, 200), sides=8)
# Rabbit-ear antenna
tvm.rod((-0.02, -0.18, 1.08), (-0.28, -0.18, 1.44), 0.008, STEEL, (200, 204, 208), sides=6)
tvm.rod((0.02, -0.18, 1.08), (0.28, -0.18, 1.44), 0.008, STEEL, (200, 204, 208), sides=6)
# Unscrewed back cover propped neatly beside the TV stand + yellow screwdriver!
tvm.box((0.44, -0.34, 0.56), (0.74, -0.30, 0.96), STEEL, (52, 54, 58))        # removed rear panel
tvm.box((0.48, -0.42, 0.56), (0.52, -0.26, 0.59), PLASTER_T, (226, 184, 58)) # screwdriver handle
tvm.rod((0.50, -0.26, 0.575), (0.50, -0.14, 0.575), 0.006, STEEL, (200, 204, 208), sides=6)
tvm.solid((-0.78, -0.46, 0), (0.78, 0, 0.56))
tvm.solid((-0.36, -0.42, 0.56), (0.36, 0, 1.08))
tv.occupies((-0.78, -0.46, 0), (0.78, 0, 1.45))
tvm.make()

# Sofa (1702, front -y -> facing 90 makes it face +y south directly toward the TV!)
prop(1702, 3.85, 2.05, 90)
# Armchair (1735, front -y -> facing 145 looks east-south toward coffee table & TV!)
prop(1735, 5.20, 3.30, 145)

# Low walnut coffee table (centered between sofa & TV)
ct = sets.Set(p, 'coffee table', (3.85, 3.55, F), 270, 242)
ctm = ct.mesh
ctm.box((-0.58, -0.32, 0.38), (0.58, 0.32, 0.43), PLANK_T, (136, 98, 62))
for lx in (-0.52, 0.46):
    for ly in (-0.26, 0.20):
        ctm.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.38), PLANK_T, (98, 70, 44))
ctm.box((-0.28, -0.16, 0.43), (0.04, 0.14, 0.45), PLASTER_T, (226, 220, 198))  # manual/notebook
ctm.box((-0.22, -0.10, 0.45), (-0.02, 0.08, 0.47), PLASTER_T, (108, 128, 146))
ctm.solid((-0.58, -0.32, 0), (0.58, 0.32, 0.43))
ct.occupies((-0.58, -0.32, 0), (0.58, 0.32, 0.60))
ctm.make()
sets.cup(p, (4.16, 3.58, F + 0.43), 0, (238, 232, 218), mug=True, seed=243)

# Bookcase with repair manuals & boxed spare gadgets on east living-room wall (x = X_ML, y = 2.05, facing 0 -> -y is +x west into room!)
bc = sets.Set(p, 'living bookcase', (X_ML, 2.05, F), 0, 244)
bcm = bc.mesh
bcm.box((-0.62, -0.34, 0.0), (0.62, -0.02, 1.82), PLANK_T, (112, 80, 50))
for sz in (0.14, 0.56, 0.98, 1.40):
    bcm.box((-0.58, -0.36, sz), (0.58, -0.04, sz + 0.03), PLANK_T, (146, 108, 72))
    # Coloured manuals / binders / boxes
    for bx, bw, bh, col in ((-0.52, 0.08, 0.28, DENIM), (-0.42, 0.06, 0.25, RUST), (-0.34, 0.09, 0.27, SAGE),
                            (-0.18, 0.07, 0.29, OCHRE), (-0.08, 0.06, 0.24, (92, 96, 102)), (0.18, 0.32, 0.22, (168, 152, 126))):
        bcm.box((bx, -0.31, sz + 0.03), (bx + bw, -0.08, sz + 0.03 + bh), PLASTER_T, col)
bcm.solid((-0.62, -0.36, 0), (0.62, 0.0, 1.82))
bc.occupies((-0.62, -0.36, 0), (0.62, 0.0, 1.85))
bcm.make()

# Framed state map + game photo on living room walls (clear of windows!)
sets.picture(p, (X_ML, 0.45, F), 0, image=pictures.state_map((-200, -1200), (1600, 0), (512, 384)),
             width=0.88, height=0.66, z=1.56, mount=0.03, frame=WALNUT)
hang(3.85, Y_LM - 0.01, F + 1.86, 270, CAL_T, 0.46, 0.46, 'living_cal')

# Coat hooks right beside the front door on the east return wall (y = 0.05..0.55)
prop(2253, X_W - 0.42, Y_N + 0.45, 0)  # corner houseplant

# ==================================================================================================== DINING ROOM (F = -1.64)
# Oak dining table (centered at x = -0.35, y = 7.85 beside deck window W_DN!) with 4 chairs facing IN!
DT_X, DT_Y = -0.45, 7.85
dt = sets.Set(p, 'dining table', (DT_X, DT_Y, F), 270, 250)
dtm = dt.mesh
dtm.box((-0.78, -0.46, 0.70), (0.78, 0.46, 0.75), PLANK_T, (176, 134, 88))
for lx in (-0.70, 0.64):
    for ly in (-0.38, 0.32):
        dtm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.70), PLANK_T, (112, 78, 48))
dtm.vessel((0.0, 0.0, 0.75), 0.11, 0.12, 0.012, 0.06, (226, 222, 210), (192, 118, 62))
dtm.solid((-0.78, -0.46, 0), (0.78, 0.46, 0.75))
dt.occupies((-0.78, -0.46, 0), (0.78, 0.46, 0.90))
dtm.make()
sets.cup(p, (DT_X - 0.36, DT_Y - 0.22, F + 0.75), 0, (108, 132, 146), mug=True, seed=251)
# 4 dining chairs (1720, front -y -> facing 90 looks +y south IN toward table; facing 270 looks -y north IN!)
prop(1720, DT_X - 0.38, DT_Y - 0.90, 90)
prop(1720, DT_X + 0.38, DT_Y - 0.90, 90)
prop(1720, DT_X - 0.38, DT_Y + 0.90, 270)
prop(1720, DT_X + 0.38, DT_Y + 0.90, 270)

# Wooden sideboard on partition wall south of bath door (x = X_PART + 0.07, y = 9.48, facing 0 -> -y is +x west into dining!)
sb = sets.Set(p, 'sideboard', (X_PART + 0.07, 9.48, F), 0, 255)
sbm = sb.mesh
sbm.box((-0.58, -0.40, 0.0), (0.58, -0.02, 0.84), PLANK_T, (138, 98, 62))
sbm.box((-0.62, -0.43, 0.84), (0.62, 0.0, 0.88), PLANK_T, (164, 120, 78))
sbm.solid((-0.62, -0.43, 0), (0.62, 0.0, 0.88))
sb.occupies((-0.62, -0.43, 0), (0.62, 0.0, 1.15))
sbm.make()
sets.telephone(p, (X_PART + 0.30, 9.48, F + 0.88), 0, (72, 92, 108), seed=256)

# ==================================================================================================== KITCHEN (F = -1.64)
# South wall kitchen counter (y = Y_S, x = -2.55..-0.35 -> sink centered right under south window W_KS at x = -1.78!)
kc = sets.Set(p, 'kitchen counter', (-1.45, Y_S, F), 270, 260)
km = kc.mesh
km.box((-1.10, -0.64, 0.0), (1.10, -0.02, 0.86), PLASTER_T, (118, 134, 108))     # retro olive-sage cabinets
km.box((-1.11, -0.66, 0.0), (1.11, -0.63, 0.10), PLASTER_T, (72, 82, 66))        # kickplate
for dx in (-0.82, -0.28, 0.28, 0.82):
    km.box((dx - 0.22, -0.655, 0.16), (dx + 0.22, -0.635, 0.78), PLASTER_T, (134, 150, 122))
    km.box((dx + 0.12, -0.67, 0.48), (dx + 0.15, -0.65, 0.62), STEEL, (206, 210, 214))
km.box((-1.13, -0.68, 0.86), (1.13, -0.02, 0.91), PLASTER_T, (226, 222, 206))    # cream laminate worktop
# Sink basin centered at world x = -1.78 -> local x = -1.78 - (-1.45) = -0.33
km.box((-0.68, -0.54, 0.91), (0.02, -0.14, 0.92), STEEL, (108, 114, 120))
km.rod((-0.33, -0.34, 0.92), (-0.33, -0.34, 0.926), 0.036, STEEL, (42, 44, 48), sides=8)
km.box((0.10, -0.44, 0.91), (0.20, -0.34, 0.95), PLASTER_T, (226, 198, 72))      # dish sponge
# Ceramic bowl on right counter
km.vessel((0.68, -0.34, 0.91), 0.12, 0.12, 0.012, 0.07, (226, 222, 210), (192, 146, 86))
km.solid((-1.13, -0.68, 0), (1.13, 0, 0.91))
kc.occupies((-1.13, -0.68, 0), (1.13, 0, 1.05))
km.make()
sets.tap(p, (-1.78, Y_S - 0.12, F + 0.91), 270, seed=261)
# Cooker/stove with real rings, knobs & oven handle cleanly beside counter (x = 0.14, y = Y_S -> 11 cm gap!)
sets.cooker(p, (0.14, Y_S, F), 270, (228, 226, 216), splash=True, width=0.68, seed=262)

# Fridge on partition wall (x = X_PART + 0.44, y = 13.55, facing 0 -> clear of south counter & bed door!)
prop(2147, X_PART + 0.44, 13.55, 0)
# Coffee brewer & mug counter beside fridge (x = X_PART + 0.07, y = 12.40, facing 0 -> -y is +x west into kitchen!)
cc = sets.Set(p, 'coffee counter', (X_PART + 0.07, 12.40, F), 0, 263)
ccm = cc.mesh
ccm.box((-0.44, -0.56, 0.0), (0.44, -0.02, 0.86), PLASTER_T, (118, 134, 108))
ccm.box((-0.47, -0.59, 0.86), (0.47, 0.0, 0.91), PLASTER_T, (226, 222, 206))
ccm.solid((-0.47, -0.59, 0), (0.47, 0.0, 0.91))
cc.occupies((-0.47, -0.59, 0), (0.47, 0.0, 1.35))
ccm.make()
prop(2500, X_PART + 0.34, 12.26, 0, z=F + 0.91, collide=False)
sets.cup(p, (X_PART + 0.36, 12.64, F + 0.91), 0, (238, 232, 218), mug=True, seed=264)

# ==================================================================================================== UTILITY / LAUNDRY NOOK (F = -1.64)
sets.washers(p, (-4.15, Y_LM + 0.07, F), 90, count=1, dryers=True, colour=(228, 230, 226), baskets=1, seed=270)
sets.shelves(p, (X_E, 6.22, F), 0, units=1, levels=3, height=1.65,
             goods=('cleaning', 'paper'), frame='metalic_64', colour=(142, 150, 156), seed=272)

# ==================================================================================================== BATHROOM (F = -1.64)
sets.bathroom(p, (-4.72, Y_BB - 0.06, F), 270, width=3.40, mirror='real', basin=2523,
              tiles='mp_gs_kitchwall', tile_colour=(222, 234, 236), towel=(72, 108, 124), tub=True, seed=280)

# ==================================================================================================== BEDROOM (F = -1.64)
# Bed at x = -5.20 with slim custom nightstand tucked against east wall -> 1.42 m clear space before bedroom door!
sets.bed(p, (-5.20, Y_BB + 0.06, F), 90, model=2302, stands=0, lamp=False, rug='ab_rug', shade=(226, 198, 146), seed=290)
ns = sets.Set(p, 'nightstand', (-6.39, Y_BB + 0.06, F), 90, 291)
ns.mesh.box((-0.20, -0.38, 0.0), (0.20, -0.02, 0.54), PLANK_T, (152, 114, 76))
ns.mesh.box((-0.21, -0.40, 0.54), (0.21, -0.01, 0.57), PLANK_T, (176, 134, 92))
ns.mesh.rod((0.0, -0.20, 0.57), (0.0, -0.20, 0.78), 0.02, STEEL, (192, 166, 98), sides=6)
ns.mesh.rod((0.0, -0.20, 0.78), (0.0, -0.20, 0.96), 0.11, PLASTER_T, (226, 198, 146), sides=8, end_radius=0.07)
ns.mesh.solid((-0.21, -0.40, 0), (0.21, 0, 0.57))
ns.occupies((-0.21, -0.40, 0), (0.21, 0, 0.96))
ns.mesh.make()
# Wooden dresser against south wall (x = -5.55, y = Y_S, clear of south window W_BRS at -4.26..-3.41!)
dr = sets.Set(p, 'bedroom dresser', (-5.55, Y_S, F), 270, 292)
drm = dr.mesh
drm.box((-0.52, -0.46, 0.0), (0.52, -0.02, 0.86), PLANK_T, (142, 104, 68))
drm.box((-0.55, -0.48, 0.86), (0.55, -0.02, 0.90), PLANK_T, (166, 124, 82))
for dz in (0.14, 0.36, 0.58):
    drm.box((-0.46, -0.48, dz), (0.46, -0.45, dz + 0.16), PLANK_T, (154, 114, 76))
    drm.box((-0.14, -0.50, dz + 0.06), (0.14, -0.47, dz + 0.09), STEEL, (196, 168, 92))
drm.box((0.18, -0.34, 0.90), (0.36, -0.22, 1.00), STEEL, (54, 58, 62))           # alarm clock
drm.solid((-0.55, -0.48, 0), (0.55, 0, 0.90))
dr.occupies((-0.55, -0.48, 0), (0.55, 0, 1.05))
drm.make()
# Tall wooden wardrobe on partition wall (x = X_PART - 0.07, y = 13.70, clear of bed door!)
wr = sets.Set(p, 'bedroom wardrobe', (X_PART - 0.07, 13.65, F), 180, 294)
wrm = wr.mesh
wrm.box((-0.62, -0.56, 0.0), (0.62, -0.02, 1.98), PLANK_T, (118, 86, 56))
wrm.box((-0.58, -0.58, 0.08), (-0.02, -0.55, 1.90), PLANK_T, (144, 106, 70))
wrm.box((0.02, -0.58, 0.08), (0.58, -0.55, 1.90), PLANK_T, (144, 106, 70))
wrm.solid((-0.62, -0.58, 0), (0.62, 0, 1.98))
wr.occupies((-0.62, -0.58, 0), (0.62, 0, 2.00))
wrm.make()

# --- House ceiling lamps & floor lamp (no cone-shaped shades) ---
sets.ceiling_lamps(p, (3.55, 2.925, F), 270, H - F, rows=2, columns=1, spacing=(2.0, 1.91), style='globe', colour=(255, 240, 200))
sets.standard_lamp(p, (5.40, 4.55, F), 180, style='uplight', seed=305)
sets.ceiling_lamps(p, (DT_X, DT_Y, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='lantern', colour=(255, 222, 160))
sets.ceiling_lamps(p, (-0.75, 12.85, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='panel', colour=(255, 244, 222))
sets.ceiling_lamps(p, (-4.75, 12.75, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='dome', colour=(255, 234, 196))
sets.ceiling_lamps(p, (-4.75, 8.80, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='panel', colour=(244, 250, 252))
sets.ceiling_lamps(p, (-4.75, 6.15, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='panel', colour=(244, 248, 250))

# ---------------------------------------------------------------------------------------------------- people & day plans (life.Home)
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))

box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X_E, Y_N, G - 0.3), *local(X_W, Y_S, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)

p.ini = '''[Indoor.FixerDillimore]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

h = life.Home(p)
h.point('street', D_FRONT_C, -8.50, -2.60)
h.point('porch_foot', D_FRONT_C, -5.80, -2.15)
h.point('porch', D_FRONT_C, -2.80, -1.66)
h.point('entry', D_FRONT_C, -0.35, F)
h.point('liv', 2.20, 2.00, F)
h.point('liv_tv', 2.20, 3.85, F)
h.point('hall', 0.20, 4.35, F)
h.point('gar_top', -1.25, 4.35, F)
h.point('gar_mid', -1.25, 2.15, G)
h.point('gar_bench', -4.75, 2.90, G)
h.point('gar_ne', -1.25, -0.60, G)
h.point('gar_proj', -2.80, -0.60, G)
h.point('dining', 0.65, 6.20, F)
h.point('din_n_mid', -1.55, 6.20, F)
h.point('din_ne', -1.55, 6.95, F)
h.point('din_nw', 0.65, 6.95, F)
h.point('din_sw', 0.65, 9.80, F)
h.point('kitchen', -0.45, 11.40, F)
h.point('sink', -1.78, 13.70, F)

h.link('street', 'porch_foot', 'porch', 'entry', 'liv', 'liv_tv', 'hall', 'gar_top', 'gar_mid', 'gar_ne', 'gar_proj')
h.link('gar_mid', 'gar_bench')
h.link('hall', 'dining', 'din_nw', 'din_sw', 'kitchen', 'sink')
h.link('dining', 'din_n_mid', 'din_ne')
h.away(-10.0, -14.0, -3.10)

# Dale (homeowner/fixer), Earl (brother), Marge (neighbor)
h.spot('workbench', 'gar_bench', (-4.95, 2.90), (-1, 0), 'look', G)
h.spot('project', 'gar_proj', (-2.80, -0.45), (0, 1), 'stand', G)
h.spot('kitchen_sink', 'sink', (-1.78, 14.05), (0, 1), 'wash', F)
h.spot('din_n', 'din_ne', (DT_X - 0.38, DT_Y - 0.90), (0, 1), 'at_table', F, up=0.13)
h.spot('din_n2', 'din_nw', (DT_X + 0.38, DT_Y - 0.90), (0, 1), 'eat', F, up=0.13)
h.spot('tv_chat', 'liv_tv', (2.35, 3.85), (1, 0.4), 'talk', F)
h.spot('hall_look', 'hall', (0.45, 4.35), (1, 0), 'look', F)

h.person(161, 'man', {0: 'out', 7: 'kitchen_sink', 8: 'workbench', 12: 'din_n2', 13: 'project', 17: ('workbench', 'hall_look'), 20: 'out'})
h.person(128, 'man', {0: 'out', 9: 'din_n', 11: 'out', 15: 'din_n', 18: 'out'})
h.person(130, 'woman', {0: 'out', 10: 'tv_chat', 12: 'out', 16: 'tv_chat', 19: 'out'})

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(D_FRONT_C, -4.2, -1.64)
# Inset door openings by 3.5 cm on left/right/top so panel_low overlaps the frame cleanly on all three edges
p.opening((D_FRONT[0] + 0.035, OY_N, D_FRONT[2]), (D_FRONT[1] - 0.035, Y_N, D_FRONT[3] - 0.035), axis=1)
p.opening((X_M, D_BACK[0] + 0.035, D_BACK[2]), (OX_M, D_BACK[1] - 0.035, D_BACK[3] - 0.035), axis=0)
for axis, po, pi, _, _, u0, u1, _ in WINDOWS:
    v0, v1 = sorted((po, pi))
    if axis == 0:
        p.opening((v0, u0, SILL), (v1, u1, HEAD), axis=0)
    else:
        p.opening((u0, v0, SILL), (u1, v1, HEAD), axis=1)

p.goals = {name: local(x, y, z + 0.25) for name, (x, y, z) in {
    'front door inside': (D_FRONT_C, -0.35, F),
    'living sofa': (3.55, 1.35, F),
    'living tv': (3.55, 4.15, F),
    'hall landing': (0.20, 4.35, F),
    'garage stairs top': (-1.25, 4.30, F),
    'garage stairs bottom': (-1.25, 2.05, G),
    'garage workbench': (-5.00, 3.35, G),
    'garage project bench': (-2.80, -0.55, G),
    'garage parts bay': (-4.40, 4.15, G),
    'dining table': (-0.45, 6.45, F),
    'kitchen sink': (-1.78, 13.80, F),
    'back door inside': (0.15, 11.55, F),
    'utility nook': (-3.65, 6.15, F),
    'bathroom': (-3.85, 8.20, F),
    'bedroom': (-3.65, 11.40, F),
}.items()}

EYES = [local(*q) for q in (
    (D_FRONT_C, -0.35, F + 1.6), (3.55, 1.15, F + 1.6), (2.35, 3.90, F + 1.6),
    (0.20, 4.35, F + 1.6), (-1.25, 4.25, F + 1.6), (-1.25, 2.05, G + 1.6),
    (-4.60, 2.60, G + 1.6), (-3.80, -0.55, G + 1.6), (-4.40, 4.05, G + 1.6),
    (-0.45, 6.25, F + 1.6), (0.15, 11.55, F + 1.6), (-1.65, 13.60, F + 1.6),
    (-3.85, 6.15, F + 1.6), (-4.25, 8.40, F + 1.6), (-3.85, 12.20, F + 1.6),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((0.5, -17.5, 0.2), (0.5, -1.5, -0.5), (1280, 800), 60)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-0.4, 6.5, 22.0), (-0.4, 6.52, 0.0), (1280, 800), 54, cut=B.position[2] + 0.80)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((2.25, -0.45, F + 1.62), (3.85, 4.35, F + 0.82), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-0.85, -0.55, G + 1.68), (-5.85, 3.65, G + 1.05), (1280, 800), 84)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    dining = look((0.85, 5.55, F + 1.62), (-1.65, 13.50, F + 0.95), (1280, 800), 80)
    dining.save(os.path.join(folder, 'dining.png'))
    bedroom = look((-3.10, 11.45, F + 1.62), (-6.10, 12.85, F + 0.85), (1280, 800), 82)
    bedroom.save(os.path.join(folder, 'bedroom.png'))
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
