"""Whetstone Woodcarver's Barn Workshop in cw_barnie (-1424, -1490).

A 1992 rural carving barn where a farmer makes carved wooden animals and spinning whirligigs:
- Huge old hand-hewn timber-frame bents, pegged knee braces and king-post trusses under the soaring 9.2 m clerestory nave
- Raised sawdust-dusted wide-plank floor (F = 0.14, cleanly above every face of the sloped terrain and original barn floor)
- Back barn-board partition wall closing the workshop cleanly inside the south bay while keeping the north half authentic
- Full-width timber hay loft (z = 3.38) piled with golden hay bales, burlap sacks, wood crates, and a sturdy rung ladder
- Vintage cast-iron vertical band saw with spoked wheel housings, tilting iron table, thin blade, horse blank, and sawdust mound
- Heavy timber carving workbench with bench vise, chisels, wooden mallet, hand plane, and half-carved trotting horse
- An old stamped red-iron tractor seat welded onto a pipe tripod pedestal as the carver's stool
- Paint & finishing bench bathed in daylight from the east side door/window with open paint tins, brushes, and whirligig blades
- Rows of painted wooden roosters, galloping horses, ducks, and whirligigs hanging and drying on taut overhead twine lines
- Chickens' wooden nest boxes along the west wall with golden straw, speckled eggs, perches, feeder, and enamel waterer
- Cast-iron potbelly stove with vertical stovepipe, hearth plate, firewood box, and chopping block with hatchet
- Hanging brass/iron hurricane storm lanterns with glowing amber glass globes and subtle shafts of clerestory daylight
- Folk-art sales display shelf and walnut writing desk with cash box, order ledger, August 1992 calendar, and chalkboard orders
- Real double barn doors at the south main arch and a low panel side door + clear glass window on the east opening.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import dff
import scene
import sets
import txd
from place import Place

p = Place('BarnWorkshop', 'cw_barnie', (-1424, -1490), 102700, shared=True)
B = p.building

# Exact barn inner rectangle measured from cw_barnie's sw_barnfloor1 floor vertices:
# SW=(-6.422,-15.062), SE=(7.812,-14.375), NW=(-7.844,14.359), NE=(6.398,15.039)
# That's 14.25 m wide x 29.45 m long, rotated +2.76 deg inside cw_barnie's own mesh.
_SW = np.array([-6.422, -15.062])
_SE = np.array([7.812, -14.375])
_NW = np.array([-7.844, 14.359])
_NE = np.array([6.398, 15.039])
BO = (_SW + _SE + _NW + _NE) / 4.0
UX = _SE - _SW
UX = UX / np.linalg.norm(UX)
UY = _NW - _SW
UY = UY / np.linalg.norm(UY)
DEG = math.degrees(math.atan2(UX[1], UX[0]))   # ~ +2.764 deg
BARN_ROWS = np.array([
    [UX[0], UY[0], 0.0],
    [UX[1], UY[1], 0.0],
    [0.0,   0.0,   1.0],
], float)


def buv(u, v, z=0.0):
    """Barn-aligned (u, v, z) -> Place local (x, y, z)."""
    xy = BO + u * UX + v * UY
    return (float(xy[0]), float(xy[1]), float(z))


def world_pt(u, v, z=0.0):
    return p.world(buv(u, v, z))[0]


def dir_to_barn_uv(x, y):
    d = np.array([x, y]) - BO
    return float(d @ UX), float(d @ UY)


# Helper: create a sets.Set whose origin is at barn-aligned (u, v, z) and rotated by barn DEG + rel_deg.
# NOTE: sets.Set(facing) rotates local +y toward facing+90? Wait: check exact Set rotation convention:
# In sets.py, facing=270 puts Set local axes aligned with building axes (x->x, y->y).
def bset(name, u, v, z=0.0, rel_deg=0.0, seed=0):
    return sets.Set(p, name, buv(u, v, z), 270.0 + DEG + rel_deg, seed)


# Room bounds in aligned (u, v) coordinates
U0, U1 = -7.08, 7.08       # inner faces of west & east barn walls (14.16 m wide)
V0, V1 = -14.68, -2.20     # inner south wall to back partition wall (12.48 m deep)
F = 0.14                   # raised plank floor: >= 6.5 cm above highest ground (0.075) & 12.4 cm above cw_barnie floor (0.016)
LOFT_Z = 3.42              # 4 cm above cw_barnie's 3.38 side loft rim -> zero z-fighting / zero floor check overlap
LOFT_V0 = -6.80            # front edge of the hay loft bridge across the back end

# Exact door openings measured from cw_barnie in (u, v)
# South main arch: u = [-2.50, +2.50], v = -14.83, z = [0.02, 2.77] (chamfered corners down to 2.06)
S_DOOR_V = -14.77          # door leaf center plane inside south wall thickness (-14.86..-14.68)
S_DOOR_HALF = 1.20         # each 'barn' door leaf is 1.20 m wide x 2.19 m high
S_OPEN_HALF = 1.205        # clear opening half-width inside framing

# East side door: u = +7.31, v = [-12.64, -9.02], z = [0.02, 2.117]
E_WALL_U = 7.26            # east door plane inside east wall thickness (7.08..7.45)
E_DOOR_V0 = -11.65         # 'panel_low' door is 0.95 x 1.92 m (top = 0.14 + 1.92 = 2.06 < 2.117)
E_DOOR_V1 = E_DOOR_V0 + 0.95
E_WIN_V0, E_WIN_V1 = -10.45, -9.25
E_WIN_Z0, E_WIN_Z1 = 0.92, 1.96

# ---------------------------------------------------------------------------------------------------- remove ugly ramp from cw_barnie
def _drop_ramp_tris(v, t):
    """Boolean mask of triangles to KEEP in cw_barnie: removes only the central sloped ramp (u in [-2.45,2.45], v in [-12.05,5.15])."""
    tris = v[t]
    d = tris[:, :, :2] - BO
    u = d @ UX
    vv = d @ UY
    zmin = tris[:, :, 2].min(1)
    zmax = tris[:, :, 2].max(1)
    # Ramp footprint in (u, v) excluding ground floor (zmax < 0.10) and loft deck rim (zmin > 3.08)
    in_u = (u.min(1) > -2.55) & (u.max(1) < 2.55)
    in_v = (vv.min(1) > -12.15) & (vv.max(1) < 5.20)
    is_ramp = in_u & in_v & (zmax > 0.10) & (zmin < 3.08)
    return ~is_ramp


new_parts = []
for part in B.parts:
    keep = _drop_ramp_tris(part.v, part.t)
    new_parts.append(dff.Part(
        part.v, part.t[keep], np.asarray(part.mat)[keep], part.materials,
        part.uv, part.normal, part.day, part.night, flags=part.flags,
    ))

# Same filter for cw_barnie's collision mesh
old_col = B.collision
col_keep = _drop_ramp_tris(old_col.v, old_col.t)
new_col = col.Collision(old_col.name, old_col.model)
new_col.v = old_col.v.copy()
new_col.t = old_col.t[col_keep].copy()
new_col.mat = old_col.mat[col_keep].copy() if len(old_col.mat) else old_col.mat
new_col.boxes = list(old_col.boxes)
new_col.spheres = list(old_col.spheres)
new_col.cover = old_col.cover.copy() if getattr(old_col, 'cover', None) is not None else None
new_col.light = old_col.light[col_keep].copy() if len(old_col.light) else old_col.light
p.change_building(new_parts, new_col)
B = p.building

# ---------------------------------------------------------------------------------------------------- textures
p.texture('sw_barnwood2', like=('cuntwf', 'sw_barnwood2'))
p.texture('sw_barnwood1', like=('cuntwf', 'sw_barnwood1'))
p.texture('sw_barnfloor1', like=('cuntwf', 'sw_barnfloor1'))


def _font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# 1. Sawdust-dusted aged wide-plank floor (natural weathered brown oak/pine, NO bright stripes)
rng = np.random.RandomState(42)
fl = np.zeros((256, 256, 3), dtype=float)
fl[:, :] = (108, 78, 52)
for i in range(0, 256, 32):
    fl[:, i:i + 32] += rng.uniform(-9, 9)
    fl[:, i:i + 2] = (42, 29, 18)
    j = (i * 5 + 37) % 256
    fl[j:j + 2, i:i + 32] = (46, 32, 20)
    for _ in range(20):
        gx = i + rng.randint(2, 30)
        fl[:, gx] += rng.uniform(-7, 6)
# Light scattered warm pine sawdust flecks
specks = rng.random((256, 256))
dust_mask = specks > 0.94
fl[dust_mask] = fl[dust_mask] * 0.45 + np.array([186, 152, 98]) * 0.55
fl += rng.normal(0, 4.0, (256, 256, 1))
FLOOR_T = p.texture('bw_floor', Image.fromarray(np.clip(fl, 0, 255).astype(np.uint8)), plain=True)

# 2. Hand-hewn dark old oak timber frame texture
tb = np.zeros((128, 128, 3), dtype=float)
tb[:, :] = (82, 56, 36)
for x in range(128):
    tb[:, x] += rng.uniform(-7, 7)
for _ in range(28):
    y0 = rng.randint(0, 128)
    tb[y0:y0 + 1, :] -= rng.uniform(5, 16)
# Subtle vertical split checks
for x in (22, 69, 103):
    tb[10:90, x] *= 0.68
tb += rng.normal(0, 4, (128, 128, 1))
TIMBER_T = p.texture('bw_timber', Image.fromarray(np.clip(tb, 0, 255).astype(np.uint8)), plain=True)

# 3. Rough-sawn warm honey pine planks (benches, loft deck, ladder, nest boxes, shelves)
pn = np.zeros((128, 128, 3), dtype=float)
pn[:, :] = (164, 122, 74)
for y in range(0, 128, 16):
    pn[y:y + 16, :] += rng.uniform(-11, 11)
    pn[y:y + 1, :] = (78, 54, 32)
pn += rng.normal(0, 4.5, (128, 128, 1))
PINE_T = p.texture('bw_pine', Image.fromarray(np.clip(pn, 0, 255).astype(np.uint8)), plain=True)

# 4. Golden hay bale / straw texture with dark twine marks
hy = np.zeros((128, 128, 3), dtype=float)
hy[:, :] = (188, 152, 78)
for _ in range(420):
    x0, y0 = rng.randint(0, 128), rng.randint(0, 128)
    ln = rng.randint(8, 28)
    ang = rng.uniform(-0.35, 0.35)
    c = np.array([rng.uniform(158, 224), rng.uniform(124, 186), rng.uniform(52, 106)])
    for s in range(ln):
        xx = int(x0 + s * math.cos(ang)) % 128
        yy = int(y0 + s * math.sin(ang)) % 128
        hy[yy, xx] = c
hy[:, 26:29] = (92, 72, 46)
hy[:, 98:101] = (92, 72, 46)
HAY_T = p.texture('bw_hay', Image.fromarray(np.clip(hy, 0, 255).astype(np.uint8)), plain=True)

# 5. Pale warm pine sawdust pile texture
sd = np.zeros((128, 128, 3), dtype=float)
sd[:, :] = (168, 136, 86)
sd += rng.normal(0, 12, (128, 128, 1))
for _ in range(260):
    x0, y0 = rng.randint(0, 128), rng.randint(0, 128)
    sd[y0:y0 + 2, x0:x0 + 4] = rng.uniform(140, 198) * np.array([1.0, 0.82, 0.54])
SAWDUST_T = p.texture('bw_sawdust', Image.fromarray(np.clip(sd, 0, 255).astype(np.uint8)), plain=True)

# 6. Matte neutral texture for coloured metal, painted folk art, ironwork, glass frames
pt = np.random.RandomState(43).normal(236, 4, (64, 64, 1)).repeat(3, 2)
PAINT_T = p.texture('bw_paint', Image.fromarray(np.clip(pt, 0, 255).astype(np.uint8)), plain=True)

# 7. Exterior hanging wood sign above the South barn arch
ex = Image.new('RGB', (512, 128), (92, 46, 34))
dex = ImageDraw.Draw(ex)
for yy in range(0, 128, 16):
    dex.line((0, yy, 512, yy), fill=(72, 34, 24), width=2)
dex.rectangle((8, 8, 503, 119), outline=(232, 212, 168), width=5)
dex.text((256, 46), 'WHETSTONE CARVINGS', font=_font(36, 'georgiab'), fill=(246, 232, 194), anchor='mm')
dex.text((256, 88), 'WOODEN ANIMALS  &  WHIRLIGIGS', font=_font(20, 'arialbd'), fill=(236, 198, 118), anchor='mm')
EXT_SIGN_T = p.texture('bw_ext_sign', ex)

# 8. Workshop Chalkboard Order List (one subtle 1992 joke!)
ch = Image.new('RGB', (512, 256), (34, 42, 38))
dch = ImageDraw.Draw(ch)
dch.rectangle((8, 8, 503, 247), outline=(126, 88, 52), width=8)
dch.text((256, 38), 'ORDERS  -  AUGUST 1992', font=_font(26, 'georgiab'), fill=(238, 214, 134), anchor='mm')
dch.line((36, 58, 476, 58), fill=(238, 214, 134), width=2)
orders = [
    ('1. Red Rooster - Miller farm', '$28  DONE'),
    ('2. Whirligig man chopping wood', '$45  PAINT'),
    ('3. Trotting Horse - Angel Pine', '$65  CARVE'),
    ('4. Pair of Mallard Ducks', '$38  WAIT'),
    ('5. Cow vane (NO UFOs - stop asking)', '$50  MAYBE'),
]
for i, (txt, st) in enumerate(orders):
    y = 84 + i * 28
    dch.text((40, y), txt, font=_font(18, 'arialbd'), fill=(236, 234, 224), anchor='lm')
    dch.text((472, y), st, font=_font(16, 'arialbd'), fill=(232, 196, 112), anchor='rm')
dch.text((256, 224), 'Watch the band saw  -  Cash only', font=_font(15, 'arial'), fill=(192, 206, 194), anchor='mm')
CHALK_T = p.texture('bw_chalk', ch)

# 9. Plywood pattern template board (rooster, horse, duck, owl outlines)
pat = Image.new('RGB', (256, 256), (186, 148, 98))
dp = ImageDraw.Draw(pat)
dp.rectangle((6, 6, 249, 249), outline=(104, 72, 42), width=5)
dp.text((128, 24), 'CARVING PATTERNS', font=_font(17, 'arialbd'), fill=(58, 40, 26), anchor='mm')
# Rooster silhouette
dp.ellipse((34, 76, 98, 122), outline=(42, 30, 20), width=3)
dp.polygon([(84, 84), (108, 60), (114, 78), (96, 96)], outline=(42, 30, 20), width=3)
dp.polygon([(38, 88), (18, 64), (26, 98), (36, 108)], outline=(42, 30, 20), width=3)
dp.line((58, 122, 58, 140), fill=(42, 30, 20), width=3)
dp.line((76, 122, 76, 140), fill=(42, 30, 20), width=3)
dp.text((66, 152), 'ROOSTER 14"', font=_font(12, 'arialbd'), fill=(58, 40, 26), anchor='mm')
# Horse silhouette
dp.rectangle((146, 86, 212, 114), outline=(42, 30, 20), width=3)
dp.polygon([(204, 86), (222, 58), (236, 64), (222, 92)], outline=(42, 30, 20), width=3)
dp.line((154, 114, 148, 140), fill=(42, 30, 20), width=3)
dp.line((170, 114, 174, 140), fill=(42, 30, 20), width=3)
dp.line((194, 114, 198, 140), fill=(42, 30, 20), width=3)
dp.line((208, 114, 214, 140), fill=(42, 30, 20), width=3)
dp.text((186, 152), 'HORSE 18"', font=_font(12, 'arialbd'), fill=(58, 40, 26), anchor='mm')
# Duck & Whirligig prop
dp.ellipse((34, 182, 100, 216), outline=(42, 30, 20), width=3)
dp.ellipse((86, 168, 112, 190), outline=(42, 30, 20), width=3)
dp.text((70, 232), 'MALLARD', font=_font(12, 'arialbd'), fill=(58, 40, 26), anchor='mm')
dp.polygon([(140, 196), (232, 184), (232, 198), (140, 210)], outline=(120, 42, 34), width=3)
dp.ellipse((178, 188, 194, 204), outline=(120, 42, 34), width=3)
dp.text((186, 232), 'PROP BLADE', font=_font(12, 'arialbd'), fill=(58, 40, 26), anchor='mm')
PATTERN_T = p.texture('bw_pattern', pat)

# 10. August 1992 Whetstone farm calendar
cal = Image.new('RGB', (256, 256), (242, 236, 220))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 72), fill=(116, 46, 36))
dc.text((128, 28), 'WHETSTONE FEED', font=_font(22, 'georgiab'), fill=(246, 238, 216), anchor='mm')
dc.text((128, 54), 'AUGUST 1992', font=_font(17, 'arialbd'), fill=(238, 214, 134), anchor='mm')
for i, ch_d in enumerate(('S', 'M', 'T', 'W', 'T', 'F', 'S')):
    dc.text((22 + i * 35, 92), ch_d, font=_font(15, 'arialbd'), fill=(142, 48, 38) if i == 0 else (58, 46, 36), anchor='mm')
dc.line((10, 105, 246, 105), fill=(176, 168, 154), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        xx, yy = 22 + c * 35, 122 + r * 22
        if day == 22:
            dc.ellipse((xx - 11, yy - 9, xx + 11, yy + 9), outline=(142, 48, 38), width=2)
        dc.text((xx, yy), str(day), font=_font(14, 'arialbd'), fill=(42, 34, 26), anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=(92, 62, 38), width=4)
CAL_T = p.texture('bw_cal', cal)

# 11. Safety / workshop sign
rs = Image.new('RGB', (256, 128), (226, 186, 62))
drs = ImageDraw.Draw(rs)
drs.rectangle((6, 6, 249, 121), outline=(34, 28, 24), width=5)
drs.text((128, 44), 'CAUTION: SAWDUST', font=_font(22, 'arialbd'), fill=(30, 24, 20), anchor='mm')
drs.text((128, 84), 'NO SMOKING INSIDE', font=_font(20, 'arialbd'), fill=(148, 36, 28), anchor='mm')
RULES_T = p.texture('bw_rules', rs)

# Deepened colours so painted iron & folk art stay rich under the renderer's bright daylight
IRON = (28, 30, 34)
SAW_GREEN = (34, 62, 46)
TRACTOR_RED = (128, 28, 22)
RUST = (88, 42, 24)
BRASS = (168, 130, 52)
CREAM = (204, 194, 170)
BARN_RED = (118, 26, 22)
SUN_YELLOW = (188, 142, 34)
SKY_BLUE = (54, 92, 124)
FOREST = (36, 72, 40)
CHESTNUT = (86, 44, 24)
DAPPLE = (146, 142, 134)
WALNUT = (72, 46, 28)
STEEL = sets.STEEL

# ---------------------------------------------------------------------------------------------------- shell: floor, partition, doorways, loft
shell = bset('barn shell', 0, 0, 0, seed=1)
sm = shell.mesh

# Main raised plank floor (F = 0.14) — cleanly above cw_barnie's 0.016 & cuntwland09b max 0.075
sm.box((U0, V0, 0.04), (U1, V1, F), FLOOR_T, (242, 234, 218), tile=1.8, solid=True)
# Threshold ramps inside South & East doorways so walking in from z=0.02 is smooth (<12 cm step)
sm.box((U1, E_DOOR_V0 - 0.08, 0.04), (E_WALL_U + 0.10, E_DOOR_V1 + 0.08, F), FLOOR_T, (226, 214, 192), tile=1.2, solid=True)

# Back vertical barn-board partition wall closing the workshop at V1 = -2.20
# Lower wide wall + middle eave band + TAPERED solid gable wall matching cw_barnie's roof slope (ZERO roof protrusion / ZERO backs!)
sm.box((U0 + 0.05, V1 - 0.02, F), (U1 - 0.05, V1 + 0.14, 2.46), 'sw_barnwood2', (214, 206, 194), tile=2.2, solid=True)
sm.box((-6.25, V1 - 0.02, 2.46), (6.25, V1 + 0.14, 3.46), 'sw_barnwood1', (212, 204, 192), tile=2.2, solid=True)
sm.box((-2.54, V1 - 0.02, 3.46), (2.54, V1 + 0.14, 6.95), 'sw_barnwood1', (208, 200, 188), tile=2.4, solid=True)
# Closed solid upper gable prism matching cw_barnie's ACTUAL sloped roof (vertical to 6.95, ridge at 8.90)!
sm.face([(-2.54, V1 - 0.02, 6.95), (2.54, V1 - 0.02, 6.95), (0.0, V1 - 0.02, 8.90)], (0, -1, 0), 'sw_barnwood1', (208, 200, 188), tile=2.4)
sm.face([(-2.54, V1 + 0.14, 6.95), (0.0, V1 + 0.14, 8.90), (2.54, V1 + 0.14, 6.95)], (0, 1, 0), 'sw_barnwood1', (208, 200, 188), tile=2.4)
sm.face([(-2.54, V1 - 0.02, 6.95), (0.0, V1 - 0.02, 8.90), (0.0, V1 + 0.14, 8.90), (-2.54, V1 + 0.14, 6.95)], (-0.8, 0, 0.6), 'sw_barnwood1', (200, 192, 180), tile=2.4)
sm.face([(2.54, V1 - 0.02, 6.95), (2.54, V1 + 0.14, 6.95), (0.0, V1 + 0.14, 8.90), (0.0, V1 - 0.02, 8.90)], (0.8, 0, 0.6), 'sw_barnwood1', (200, 192, 180), tile=2.4)
sm.solid((-2.54, V1 - 0.02, 6.95), (2.54, V1 + 0.14, 7.60))
# Dark timber battens/framing on the partition wall so it reads like real old barn construction
for bu in (-6.75, -4.6, -2.28, 0.0, 2.28, 4.6, 6.75):
    top_z = 8.65 if abs(bu) < 0.2 else (6.88 if abs(bu) < 2.35 else (3.24 if abs(bu) < 6.2 else 2.42))
    sm.box((bu - 0.09, V1 - 0.10, F), (bu + 0.09, V1 + 0.02, top_z), TIMBER_T, (214, 204, 192))
# Solid wooden double barn-door facade on the NORTH face of the partition wall (looks authentic from north arch)
sm.box((-1.35, V1 + 0.14, 0.05), (1.35, V1 + 0.20, 2.38), TIMBER_T, (206, 192, 174))
for bx in (-1.20, 0.0, 1.20):
    sm.box((bx - 0.04, V1 + 0.18, 0.08), (bx + 0.04, V1 + 0.22, 2.35), PINE_T, (186, 152, 114))

# South main arch framing: seals cleanly from u=±1.205 to ±2.56, kept strictly inside cw_barnie's wall (-14.81..-14.66)
for side in (-1, 1):
    a, b = sorted((side * S_OPEN_HALF, side * 2.56))
    sm.box((a, -14.81, 0.04), (b, -14.66, 2.80), 'sw_barnwood2', (220, 214, 202), tile=2.0, solid=True)
# Solid header above double barn doors (F + 2.19 = 2.33 up to 2.84, filling chamfered arch!)
sm.box((-S_OPEN_HALF - 0.04, -14.81, F + 2.19), (S_OPEN_HALF + 0.04, -14.66, 2.84), 'sw_barnwood2', (220, 214, 202), tile=2.0, solid=True)
# Heavy dark timber doorposts & lintel around the double barn doors
sm.box((-S_OPEN_HALF - 0.10, -14.83, 0.06), (-S_OPEN_HALF + 0.01, -14.64, F + 2.26), TIMBER_T, (220, 210, 196))
sm.box((S_OPEN_HALF - 0.01, -14.83, 0.06), (S_OPEN_HALF + 0.10, -14.64, F + 2.26), TIMBER_T, (220, 210, 196))
sm.box((-S_OPEN_HALF - 0.12, -14.84, F + 2.19), (S_OPEN_HALF + 0.12, -14.63, F + 2.31), TIMBER_T, (220, 210, 196))
# Seal threshold bottom neatly inside south doorway
sm.box((-S_OPEN_HALF - 0.08, -14.83, 0.04), (S_OPEN_HALF + 0.08, V0, F), FLOOR_T, (226, 214, 192), tile=1.2, solid=True)

# East side opening framing: sealed down to z=0.0 so zero low gap shows beside the threshold!
sm.box((7.10, -12.68, 0.0), (7.38, E_DOOR_V0, 2.13), 'sw_barnwood2', (218, 212, 200), tile=2.0, solid=True)
sm.box((7.10, E_DOOR_V0, F + 1.92), (7.38, E_DOOR_V1, 2.13), 'sw_barnwood2', (218, 212, 200), tile=2.0, solid=True)
sm.box((7.10, E_DOOR_V1, 0.0), (7.38, E_WIN_V0, 2.13), 'sw_barnwood2', (218, 212, 200), tile=2.0, solid=True)
sm.box((7.10, E_WIN_V0, 0.0), (7.38, E_WIN_V1, E_WIN_Z0), 'sw_barnwood2', (218, 212, 200), tile=2.0, solid=True)
sm.box((7.10, E_WIN_V0, E_WIN_Z1), (7.38, E_WIN_V1, 2.13), 'sw_barnwood2', (218, 212, 200), tile=2.0, solid=True)
sm.box((7.10, E_WIN_V1, 0.0), (7.38, -8.98, 2.13), 'sw_barnwood2', (218, 212, 200), tile=2.0, solid=True)
# Dark timber trim around East door & window (slightly proud of framing, inside barn outer face)
for vv in (E_DOOR_V0 - 0.04, E_DOOR_V1 + 0.04):
    sm.box((7.08, vv - 0.04, 0.0), (7.40, vv + 0.04, F + 1.96), TIMBER_T, (214, 204, 192))
sm.box((7.08, E_DOOR_V0 - 0.06, F + 1.91), (7.40, E_DOOR_V1 + 0.06, F + 1.99), TIMBER_T, (214, 204, 192))
# Window mullions
sm.box((7.18, E_WIN_V0, E_WIN_Z0), (7.30, E_WIN_V1, E_WIN_Z0 + 0.05), TIMBER_T, (208, 198, 184))
sm.box((7.18, E_WIN_V0, E_WIN_Z1 - 0.05), (7.30, E_WIN_V1, E_WIN_Z1), TIMBER_T, (208, 198, 184))
sm.box((7.18, E_WIN_V0, E_WIN_Z0), (7.30, E_WIN_V0 + 0.05, E_WIN_Z1), TIMBER_T, (208, 198, 184))
sm.box((7.18, E_WIN_V1 - 0.05, E_WIN_Z0), (7.30, E_WIN_V1, E_WIN_Z1), TIMBER_T, (208, 198, 184))
sm.box((7.21, (E_WIN_V0 + E_WIN_V1) / 2 - 0.02, E_WIN_Z0), (7.27, (E_WIN_V0 + E_WIN_V1) / 2 + 0.02, E_WIN_Z1), TIMBER_T, (208, 198, 184))
sm.box((7.21, E_WIN_V0, (E_WIN_Z0 + E_WIN_Z1) / 2 - 0.02), (7.27, E_WIN_V1, (E_WIN_Z0 + E_WIN_Z1) / 2 + 0.02), TIMBER_T, (208, 198, 184))

# Hay loft deck strictly inside central well (u = -2.36..+2.36) -> ZERO overlap with cw_barnie's side loft planks!
sm.box((-2.36, LOFT_V0, 3.20), (2.36, V1 - 0.03, LOFT_Z), PINE_T, (204, 174, 136), tile=1.5, solid=True)
# Heavy front girder beam under the loft lip
sm.box((-2.44, LOFT_V0 - 0.14, 2.94), (2.44, LOFT_V0 + 0.18, LOFT_Z + 0.02), TIMBER_T, (212, 202, 190), solid=True)
# Timber guardrail along the front of the hay loft (leaving ladder gap at u = -1.65..-0.85)
for gu0, gu1 in ((-2.34, -1.72), (-0.76, 2.34)):
    sm.box((gu0, LOFT_V0 + 0.02, LOFT_Z + 0.86), (gu1, LOFT_V0 + 0.10, LOFT_Z + 0.94), PINE_T, (190, 160, 122))
    sm.box((gu0, LOFT_V0 + 0.02, LOFT_Z + 0.44), (gu1, LOFT_V0 + 0.09, LOFT_Z + 0.50), PINE_T, (190, 160, 122))
for pu in (-2.30, -1.72, -0.76, 0.84, 2.30):
    sm.box((pu - 0.05, LOFT_V0, LOFT_Z), (pu + 0.05, LOFT_V0 + 0.10, LOFT_Z + 0.96), TIMBER_T, (212, 202, 190))

# ---------------------------------------------------------------------------------------------------- huge old timber frame bents & king-post trusses
POST_VS = (-13.85, -10.50, -6.80, -3.10)
for pv in POST_VS:
    has_truss = abs(pv - (-10.50)) > 0.5   # trusses sit cleanly on the solid clerestory piers (never crossing open glass!)
    for side in (-1, 1):
        pu = side * 2.34
        # Heavy 22x22 cm vertical oak post standing cleanly inside cw_barnie's clerestory walls (30 cm below 6.25 sill!)
        sm.box((pu - 0.11, pv - 0.11, F), (pu + 0.11, pv + 0.11, 5.96), TIMBER_T, (214, 204, 192), solid=True)
        # Diagonal knee brace up to upper tie beam (kept cleanly inside nave)
        sm.rod((pu - side * 0.08, pv, 4.58), (pu - side * 1.05, pv, 5.82), 0.082, TIMBER_T, (202, 192, 180), sides=4)
        # Longitudinal knee braces tying straight into the overhead eave beam (NO floating tips, NO ceiling pierce!)
        if pv > -13.5:
            sm.rod((pu, pv - 0.06, 2.22), (pu, pv - 0.62, 2.90), 0.058, TIMBER_T, (202, 192, 180), sides=4)
        if pv < -3.5:
            sm.rod((pu, pv + 0.06, 2.22), (pu, pv + 0.62, 2.90), 0.058, TIMBER_T, (202, 192, 180), sides=4)
        # Outer wall post along aisle
        sm.box((side * 6.92 - 0.08, pv - 0.08, F), (side * 6.92 + 0.08, pv + 0.08, 2.38), TIMBER_T, (202, 192, 180))
    # Overhead tie beam lowered to z=5.74..5.94 (31 cm clear below cw_barnie's 6.25 clerestory sill -> ZERO floor check overlap!)
    sm.box((-2.42, pv - 0.11, 5.74), (2.42, pv + 0.11, 5.94), TIMBER_T, (212, 202, 190))
    if has_truss:
        # King-post truss rising cleanly below the gable ridge (z = 8.54)
        sm.box((-0.10, pv - 0.10, 5.94), (0.10, pv + 0.10, 8.54), TIMBER_T, (212, 202, 190))
        sm.rod((-2.34, pv, 5.90), (0.0, pv, 8.54), 0.082, TIMBER_T, (204, 194, 182), sides=4)
        sm.rod((2.34, pv, 5.90), (0.0, pv, 8.54), 0.082, TIMBER_T, (204, 194, 182), sides=4)
        sm.rod((0.0, pv, 6.42), (-1.12, pv, 7.28), 0.056, TIMBER_T, (196, 186, 174), sides=4)
        sm.rod((0.0, pv, 6.42), (1.12, pv, 7.28), 0.056, TIMBER_T, (196, 186, 174), sides=4)

# Longitudinal nave ridge beam & side plates kept strictly inside the roof shell
sm.box((-0.10, -14.45, 8.44), (0.10, V1 - 0.04, 8.64), TIMBER_T, (210, 200, 188))
for side in (-1, 1):
    sm.box((side * 2.34 - 0.09, -14.45, 5.76), (side * 2.34 + 0.09, V1 - 0.04, 5.92), TIMBER_T, (210, 200, 188))
    sm.box((side * 2.34 - 0.09, -14.45, 2.86), (side * 2.34 + 0.09, V1 - 0.04, 3.04), TIMBER_T, (210, 200, 188))

# Tall sturdy wooden rung ladder leaning cleanly against the hay loft front edge (u = -1.24)
lad_u = -1.24
for rail_u in (lad_u - 0.24, lad_u + 0.24):
    sm.rod((rail_u, LOFT_V0 - 1.18, F), (rail_u, LOFT_V0 + 0.14, LOFT_Z + 0.72), 0.036, PINE_T, (192, 160, 120), sides=6)
for step_i in range(11):
    frac = (step_i + 0.5) / 11.0
    ry = (LOFT_V0 - 1.18) + frac * 1.16
    rz = F + frac * (LOFT_Z + 0.28 - F)
    sm.rod((lad_u - 0.24, ry, rz), (lad_u + 0.24, ry, rz), 0.022, PINE_T, (210, 180, 138), sides=6)
sm.solid((lad_u - 0.28, LOFT_V0 - 1.24, F), (lad_u + 0.28, LOFT_V0 + 0.05, 1.40))

# Hay bales & burlap sacks piled up in the hay loft
hay_bales = [
    (-2.05, -3.55, LOFT_Z, 1.05, 0.56, 0.48), (-2.05, -4.18, LOFT_Z, 1.05, 0.56, 0.48),
    (-2.05, -3.86, LOFT_Z + 0.48, 0.98, 0.54, 0.46), (-0.88, -3.35, LOFT_Z, 0.96, 0.54, 0.46),
    (1.25, -3.45, LOFT_Z, 1.10, 0.58, 0.48), (1.28, -4.08, LOFT_Z, 1.08, 0.56, 0.48),
    (1.88, -4.72, LOFT_Z, 0.96, 0.54, 0.46), (1.26, -3.76, LOFT_Z + 0.48, 1.02, 0.54, 0.46),
    (1.24, -3.72, LOFT_Z + 0.94, 0.92, 0.52, 0.44), (0.16, -3.28, LOFT_Z, 0.92, 0.52, 0.44),
    (0.18, -3.28, LOFT_Z + 0.44, 0.88, 0.50, 0.44),
]
for bx, by, bz, bw, bd, bh in hay_bales:
    sm.box((bx - bw / 2, by - bd / 2, bz), (bx + bw / 2, by + bd / 2, bz + bh), HAY_T, (242, 232, 206), tile=0.75)
# Hayloft pulley block & hoist rope hanging from the ridge beam
sm.rod((0.0, -7.20, 8.44), (0.0, -7.20, 6.20), 0.016, HAY_T, (176, 148, 98), sides=5)
sm.box((-0.10, -7.30, 5.96), (0.10, -7.10, 6.22), PAINT_T, IRON)
sm.rod((-0.02, -7.20, 5.96), (-0.02, -7.20, 4.95), 0.012, HAY_T, (176, 148, 98), sides=5)

sm.make()

# Clear glass pane in the East side window
sets.glass(p)
gl = bset('east window glass', 0, 0, 0, seed=2)
gl.mesh.face([(7.26, E_WIN_V0 + 0.05, E_WIN_Z0 + 0.05), (7.26, E_WIN_V1 - 0.05, E_WIN_Z0 + 0.05),
              (7.26, E_WIN_V1 - 0.05, E_WIN_Z1 - 0.05), (7.26, E_WIN_V0 + 0.05, E_WIN_Z1 - 0.05)],
             (-1, 0, 0), 'a51_glass', (218, 226, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
gl.mesh.solid((7.24, E_WIN_V0, E_WIN_Z0), (7.28, E_WIN_V1, E_WIN_Z1))
gl.mesh.make(glass=True)

# Real swinging doors
# South double barn doors (1.20 x 2.19 m each, meeting cleanly at u = 0)
south_l = p.door('barn', buv(-S_OPEN_HALF, S_DOOR_V, F), DEG)
south_r = p.door('barn', buv(S_OPEN_HALF, S_DOOR_V, F), DEG + 180)
# East side door ('panel_low', 0.95 x 1.92 m, top fits cleanly under 2.117 lintel!)
east_door = p.door('panel_low', buv(E_WALL_U, E_DOOR_V0, F), DEG + 90)

# Exterior sign above South main barn arch
_sw, _sh, _sd = 2.90, 0.62, 0.05
_sv = np.array([
    [-_sw / 2, -_sd, 2.40], [_sw / 2, -_sd, 2.40], [_sw / 2, -_sd, 2.40 + _sh], [-_sw / 2, -_sd, 2.40 + _sh],
    [-_sw / 2, 0.02, 2.40], [_sw / 2, 0.02, 2.40], [_sw / 2, 0.02, 2.40 + _sh], [-_sw / 2, 0.02, 2.40 + _sh],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 7], [0, 7, 3], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 5, 1], [0, 4, 5]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[0, -1, 0]] * 4 + [[0, 1, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('bw_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(TIMBER_T, (108, 76, 52, 255), (1.0, 0.0, 1.0)),
]
_sv_r = _sv @ BARN_ROWS.T
_sn_r = _sn @ BARN_ROWS.T
p.wall_sign([dff.Part(_sv_r, _st, _smat, _smats, _suv, _sn_r, _sday, _sday)], buv(0.0, -15.00, F))

# ---------------------------------------------------------------------------------------------------- carving figures helper
def carved_rooster(m, cx, cy, z, scale=1.0, body_col=CREAM, comb_col=BARN_RED, tail_col=FOREST, facing_y=True):
    """Folk-art painted wooden rooster with plump body, arched tail fan, red comb, yellow beak, and wood base."""
    s = scale
    # Little wooden base plinth
    m.box((cx - 0.08 * s, cy - 0.05 * s, z), (cx + 0.08 * s, cy + 0.05 * s, z + 0.025 * s), PINE_T, (164, 124, 82))
    # Legs
    m.rod((cx - 0.02 * s, cy, z + 0.025 * s), (cx - 0.02 * s, cy, z + 0.11 * s), 0.008 * s, PAINT_T, SUN_YELLOW, sides=5)
    m.rod((cx + 0.02 * s, cy, z + 0.025 * s), (cx + 0.02 * s, cy, z + 0.11 * s), 0.008 * s, PAINT_T, SUN_YELLOW, sides=5)
    # Body
    m.box((cx - 0.11 * s, cy - 0.055 * s, z + 0.10 * s), (cx + 0.09 * s, cy + 0.055 * s, z + 0.22 * s), PAINT_T, body_col)
    # Chest & neck rising on +x side
    m.box((cx + 0.04 * s, cy - 0.04 * s, z + 0.17 * s), (cx + 0.12 * s, cy + 0.04 * s, z + 0.31 * s), PAINT_T, body_col)
    # Head + red comb + beak
    m.box((cx + 0.07 * s, cy - 0.032 * s, z + 0.28 * s), (cx + 0.14 * s, cy + 0.032 * s, z + 0.34 * s), PAINT_T, body_col)
    m.box((cx + 0.08 * s, cy - 0.012 * s, z + 0.34 * s), (cx + 0.14 * s, cy + 0.012 * s, z + 0.385 * s), PAINT_T, comb_col)
    m.box((cx + 0.14 * s, cy - 0.012 * s, z + 0.295 * s), (cx + 0.18 * s, cy + 0.012 * s, z + 0.32 * s), PAINT_T, SUN_YELLOW)
    # High curved fan tail
    m.box((cx - 0.18 * s, cy - 0.02 * s, z + 0.19 * s), (cx - 0.08 * s, cy + 0.02 * s, z + 0.34 * s), PAINT_T, tail_col)
    m.box((cx - 0.22 * s, cy - 0.016 * s, z + 0.24 * s), (cx - 0.13 * s, cy + 0.016 * s, z + 0.37 * s), PAINT_T, comb_col)


def carved_horse(m, cx, cy, z, scale=1.0, col_body=CHESTNUT, col_mane=(44, 34, 28)):
    """Folk-art painted wooden trotting horse with legs, raised neck, mane, tail, and stand."""
    s = scale
    m.box((cx - 0.18 * s, cy - 0.06 * s, z), (cx + 0.18 * s, cy + 0.06 * s, z + 0.022 * s), PINE_T, (158, 120, 78))
    # 4 legs (trotting stance)
    for lx, ly in ((-0.12, -0.03), (-0.12, 0.03), (0.10, -0.03), (0.12, 0.03)):
        m.rod((cx + lx * s, cy + ly * s, z + 0.022 * s), (cx + (lx * 0.9) * s, cy + ly * s, z + 0.15 * s), 0.014 * s, PAINT_T, col_body, sides=5)
    # Barrel body
    m.box((cx - 0.15 * s, cy - 0.055 * s, z + 0.14 * s), (cx + 0.15 * s, cy + 0.055 * s, z + 0.24 * s), PAINT_T, col_body)
    # Neck + head
    m.rod((cx + 0.10 * s, cy, z + 0.21 * s), (cx + 0.19 * s, cy, z + 0.34 * s), 0.042 * s, PAINT_T, col_body, sides=6)
    m.box((cx + 0.15 * s, cy - 0.034 * s, z + 0.31 * s), (cx + 0.27 * s, cy + 0.034 * s, z + 0.37 * s), PAINT_T, col_body)
    # Mane & tail
    m.box((cx + 0.08 * s, cy - 0.014 * s, z + 0.24 * s), (cx + 0.16 * s, cy + 0.014 * s, z + 0.36 * s), PAINT_T, col_mane)
    m.rod((cx - 0.14 * s, cy, z + 0.22 * s), (cx - 0.24 * s, cy, z + 0.12 * s), 0.02 * s, PAINT_T, col_mane, sides=5)


def whirligig(m, cx, cy, z, post_h=0.45, body_col=BARN_RED, prop_col=CREAM):
    """Spinning folk-art barn whirligig with cross-bladed propellers on a wooden dowel post."""
    m.box((cx - 0.09, cy - 0.09, z), (cx + 0.09, cy + 0.09, z + 0.024), PINE_T, (152, 114, 72))
    m.rod((cx, cy, z + 0.024), (cx, cy, z + post_h), 0.016, PINE_T, (186, 148, 102), sides=6)
    # Body + tail vane
    m.box((cx - 0.14, cy - 0.032, z + post_h - 0.04), (cx + 0.10, cy + 0.032, z + post_h + 0.05), PAINT_T, body_col)
    m.box((cx - 0.22, cy - 0.012, z + post_h - 0.01), (cx - 0.12, cy + 0.012, z + post_h + 0.11), PAINT_T, SUN_YELLOW)
    # Cross propeller blades
    m.box((cx + 0.10, cy - 0.016, z + post_h - 0.20), (cx + 0.12, cy + 0.016, z + post_h + 0.22), PAINT_T, prop_col)
    m.box((cx + 0.10, cy - 0.21, z + post_h - 0.016), (cx + 0.12, cy + 0.21, z + post_h + 0.016), PAINT_T, SKY_BLUE)
    m.rod((cx + 0.08, cy, z + post_h + 0.005), (cx + 0.14, cy, z + post_h + 0.005), 0.022, STEEL, IRON, sides=6)


def storm_lantern(m, cx, cy, z, hanging=True, rope_top=None):
    """Vintage wrought-iron kerosene storm lantern with glowing warm amber glass globe."""
    if hanging and rope_top is not None:
        m.rod((cx, cy, z + 0.30), (cx, cy, rope_top), 0.009, PAINT_T, IRON, sides=5)
    # Fuel reservoir base
    m.rod((cx, cy, z), (cx, cy, z + 0.075), 0.085, PAINT_T, RUST, sides=8)
    # Amber glowing chimney globe (warm self-lit)
    m.box((cx - 0.056, cy - 0.056, z + 0.075), (cx + 0.056, cy + 0.056, z + 0.225), PAINT_T, (255, 206, 108), light=1.9)
    # Side air tubes + top hood cap
    m.rod((cx - 0.078, cy, z + 0.06), (cx - 0.078, cy, z + 0.235), 0.012, PAINT_T, IRON, sides=5)
    m.rod((cx + 0.078, cy, z + 0.06), (cx + 0.078, cy, z + 0.235), 0.012, PAINT_T, IRON, sides=5)
    m.rod((cx, cy, z + 0.225), (cx, cy, z + 0.265), 0.088, PAINT_T, IRON, sides=8, end_radius=0.042)
    m.rod((cx, cy, z + 0.265), (cx, cy, z + 0.30), 0.036, PAINT_T, IRON, sides=6)


# ---------------------------------------------------------------------------------------------------- drying lines of painted roosters & horses
lines = bset('drying lines', 0, 0, 0, seed=3)
lm = lines.mesh
LINE_SPECS = [
    (-11.85, 3.55, ('rooster', 'horse', 'rooster', 'horse', 'rooster')),
    (-8.45, 3.45,  ('horse', 'rooster', 'whirligig', 'rooster', 'horse')),
]
for lv, lz, items in LINE_SPECS:
    # Taut twine rope between left & right central timber posts
    lm.rod((-2.34, lv, lz), (2.34, lv, lz), 0.012, HAY_T, (178, 148, 96), sides=5)
    for idx, kind in enumerate(items):
        lu = -1.72 + idx * 0.86
        drop = 0.24 + (idx % 2) * 0.14
        hang_z = lz - drop - 0.30
        # Thin suspension cord
        lm.rod((lu, lv, lz), (lu, lv, hang_z + 0.28), 0.006, HAY_T, (192, 166, 118), sides=4)
        if kind == 'rooster':
            cols = [(CREAM, BARN_RED, FOREST), (SUN_YELLOW, BARN_RED, IRON), (DAPPLE, BARN_RED, SKY_BLUE)][idx % 3]
            carved_rooster(lm, lu, lv, hang_z, scale=0.88, body_col=cols[0], comb_col=cols[1], tail_col=cols[2])
        elif kind == 'horse':
            hcol = (CHESTNUT, DAPPLE, (62, 38, 24))[idx % 3]
            carved_horse(lm, lu, lv, hang_z, scale=0.88, col_body=hcol)
        else:
            whirligig(lm, lu, lv, hang_z + 0.04, post_h=0.26, body_col=BARN_RED, prop_col=CREAM)

# Hanging hurricane storm lanterns strung along nave timber posts
for lv, side, z_lan in ((-12.35, -1, 2.55), (-12.35, 1, 2.55), (-8.65, -1, 2.55), (-8.65, 1, 2.55), (-4.95, -1, 2.55), (-4.95, 1, 2.55)):
    lu = side * 2.00
    # Iron wall bracket off timber post
    lm.box((sorted((lu, side * 2.34))[0], lv - 0.02, z_lan + 0.32), (sorted((lu, side * 2.34))[1], lv + 0.02, z_lan + 0.36), PAINT_T, IRON)
    storm_lantern(lm, lu, lv, z_lan, hanging=True, rope_top=z_lan + 0.34)
# High loft lantern
storm_lantern(lm, 0.0, -5.00, 4.95, hanging=True, rope_top=5.74)
lines.mesh.make()

# ---------------------------------------------------------------------------------------------------- vintage vertical band saw + sawdust mound (center-right!)
bsaw = bset('band saw', 1.85, -9.20, F, rel_deg=-25, seed=10)
bm = bsaw.mesh
# Heavy flared cast-iron pedestal base
bm.box((-0.38, -0.32, 0.0), (0.38, 0.32, 0.14), PAINT_T, IRON)
bm.box((-0.26, -0.24, 0.14), (0.26, 0.24, 0.72), PAINT_T, SAW_GREEN)
# Lower spoked flywheel housing
bm.rod((0.0, -0.10, 0.48), (0.0, 0.12, 0.48), 0.28, PAINT_T, SAW_GREEN, sides=14)
bm.rod((0.0, -0.12, 0.48), (0.0, -0.10, 0.48), 0.24, PAINT_T, (42, 72, 54), sides=12)
# Heavy curved C-frame neck behind blade
bm.box((-0.46, -0.11, 0.46), (-0.22, 0.11, 1.56), PAINT_T, SAW_GREEN)
bm.box((-0.46, -0.11, 1.38), (0.12, 0.11, 1.62), PAINT_T, SAW_GREEN)
# Upper spoked flywheel housing
bm.rod((0.0, -0.10, 1.54), (0.0, 0.12, 1.54), 0.28, PAINT_T, SAW_GREEN, sides=14)
bm.rod((0.0, -0.12, 1.54), (0.0, -0.10, 1.54), 0.24, PAINT_T, (42, 72, 54), sides=12)
# Machined steel tilting worktable + rip fence
bm.box((-0.28, -0.34, 0.96), (0.36, 0.34, 1.01), STEEL, (162, 168, 174))
bm.box((0.18, -0.33, 1.01), (0.22, 0.33, 1.07), STEEL, IRON)
# Thin taut steel saw blade & upper blade guide guard
bm.box((-0.01, -0.01, 0.48), (0.01, 0.01, 1.54), STEEL, (214, 218, 222))
bm.box((-0.04, -0.05, 1.18), (0.04, 0.05, 1.32), PAINT_T, IRON)
# Wood billet being scrolled on the table
bm.box((-0.16, -0.10, 1.01), (0.04, 0.12, 1.06), PINE_T, (214, 178, 126))
# Red power switch box & dust chute
bm.box((-0.46, -0.18, 0.98), (-0.34, -0.11, 1.12), PAINT_T, TRACTOR_RED)
# Pale golden sawdust mound swept around the base
bm.rod((0.06, 0.02, 0.0), (0.06, 0.02, 0.09), 0.56, SAWDUST_T, (238, 224, 192), sides=10, end_radius=0.14)
bm.solid((-0.48, -0.36, 0.0), (0.38, 0.36, 1.82))
bsaw.occupies((-0.48, -0.36, 0.0), (0.38, 0.36, 1.82))
bm.make()

# ---------------------------------------------------------------------------------------------------- carving workbench + tractor seat stool (East aisle!)
bench = bset('carving workbench', 5.85, -6.50, F, rel_deg=0, seed=11)
wm = bench.mesh
# Thick butcher-block plank top (0.86 m wide x 2.80 m long, 0.88 m high)
wm.box((-0.44, -1.40, 0.80), (0.44, 1.40, 0.88), PINE_T, (206, 174, 132), tile=1.2)
# Stout 10x10 cm timber legs & lower storage shelf
for lx in (-0.36, 0.36):
    for ly in (-1.26, 1.26):
        wm.box((lx - 0.05, ly - 0.05, 0.0), (lx + 0.05, ly + 0.05, 0.80), TIMBER_T, (186, 168, 148))
wm.box((-0.34, -1.24, 0.24), (0.34, 1.24, 0.28), PINE_T, (188, 158, 120))
# Cast-iron bench vise bolted on west front edge
wm.box((-0.56, -0.92, 0.78), (-0.42, -0.70, 0.96), PAINT_T, IRON)
wm.rod((-0.62, -0.81, 0.86), (-0.48, -0.81, 0.86), 0.015, STEEL, (192, 196, 200), sides=6)
# Half-carved wooden horse lying on the bench + chisels + wooden mallet + plane
carved_horse(wm, -0.05, 0.25, 0.88, scale=1.15, col_body=(212, 176, 128), col_mane=(168, 128, 86))
wm.rod((0.18, -0.45, 0.90), (0.18, -0.18, 0.90), 0.018, PINE_T, (196, 152, 98), sides=6)   # mallet handle
wm.box((0.12, -0.22, 0.88), (0.24, -0.12, 0.95), TIMBER_T, (162, 124, 82))                # mallet head
for k, cy in enumerate((-0.82, -0.68, -0.56)):
    wm.rod((0.10, cy, 0.895), (0.28, cy + 0.03, 0.895), 0.014, PINE_T, (158, 92, 48), sides=6)
    wm.box((0.02, cy - 0.01, 0.885), (0.12, cy + 0.01, 0.905), STEEL, (198, 202, 208))
# Hand plane + wood shavings scatter
wm.box((-0.18, -0.28, 0.88), (0.04, -0.18, 0.95), PAINT_T, IRON)
wm.rod((-0.02, 0.86, 0.88), (-0.02, 0.86, 0.915), 0.24, SAWDUST_T, (242, 226, 188), sides=8, end_radius=0.06)
# Storm lantern resting on the workbench corner
storm_lantern(wm, 0.22, 1.12, 0.88, hanging=False)
# Extra wood blocks underneath
wm.box((-0.24, -0.78, 0.28), (0.22, -0.26, 0.44), TIMBER_T, (192, 156, 112))
wm.box((-0.18, 0.14, 0.28), (0.26, 0.68, 0.42), PINE_T, (214, 182, 134))
# Sawdust drift beside bench
wm.rod((-0.62, 0.20, 0.0), (-0.62, 0.20, 0.055), 0.50, SAWDUST_T, (238, 224, 190), sides=8, end_radius=0.10)
wm.solid((-0.46, -1.42, 0.0), (0.46, 1.42, 0.88))
bench.occupies((-0.56, -1.42, 0.0), (0.46, 1.42, 1.25))
wm.make()

# Old stamped red-iron TRACTOR SEAT stool on welded pipe tripod pedestal right at the workbench!
stool = bset('tractor seat stool', 4.88, -6.52, F, rel_deg=0, seed=12)
stm = stool.mesh
# Tripod steel legs splaying out + circular footrest ring
for ang in (0, 120, 240):
    a = math.radians(ang)
    stm.rod((0.0, 0.0, 0.48), (0.24 * math.cos(a), 0.24 * math.sin(a), 0.0), 0.018, PAINT_T, IRON, sides=6)
for ang0 in range(0, 360, 45):
    a0, a1 = math.radians(ang0), math.radians(ang0 + 45)
    stm.rod((0.18 * math.cos(a0), 0.18 * math.sin(a0), 0.20), (0.18 * math.cos(a1), 0.18 * math.sin(a1), 0.20), 0.010, PAINT_T, IRON, sides=5)
# Central vertical pipe + curved flat spring bracket
stm.rod((0.0, 0.0, 0.20), (0.0, 0.0, 0.56), 0.024, PAINT_T, IRON, sides=8)
stm.box((-0.06, -0.04, 0.54), (0.04, 0.04, 0.60), PAINT_T, RUST)
# Iconic wide cupped stamped-iron tractor pan seat (faded barn-red / rusty-orange!)
stm.rod((0.0, 0.0, 0.60), (0.0, 0.0, 0.635), 0.22, PAINT_T, TRACTOR_RED, sides=10)
# Raised curved rear lip hugging the sitter's hips (facing +x toward the workbench!)
stm.box((-0.22, -0.18, 0.635), (-0.13, 0.18, 0.72), PAINT_T, TRACTOR_RED)
stm.box((-0.18, -0.22, 0.635), (-0.04, -0.15, 0.685), PAINT_T, TRACTOR_RED)
stm.box((-0.18, 0.15, 0.635), (-0.04, 0.22, 0.685), PAINT_T, TRACTOR_RED)
stm.solid((-0.24, -0.24, 0.0), (0.24, 0.24, 0.72))
stool.occupies((-0.24, -0.24, 0.0), (0.24, 0.24, 0.72))
stm.make()

# ---------------------------------------------------------------------------------------------------- paint & finishing bench (sunny East window side!)
pbench = bset('paint bench', 5.85, -13.10, F, rel_deg=0, seed=13)
pbm = pbench.mesh
pbm.box((-0.42, -1.10, 0.78), (0.42, 1.10, 0.84), PINE_T, (200, 174, 138))
for lx in (-0.34, 0.34):
    for ly in (-0.98, 0.98):
        pbm.box((lx - 0.045, ly - 0.045, 0.0), (lx + 0.045, ly + 0.045, 0.78), TIMBER_T, (186, 168, 148))
# Open paint tins (red, yellow, cream, forest green, sky blue, ochre)
tins = [
    (-0.22, -0.78, BARN_RED), (-0.18, -0.54, SUN_YELLOW), (-0.24, -0.30, CREAM),
    (-0.18, -0.06, FOREST), (-0.22, 0.18, SKY_BLUE), (-0.16, 0.42, CHESTNUT),
]
for tx, ty, tcol in tins:
    pbm.rod((tx, ty, 0.84), (tx, ty, 0.99), 0.072, STEEL, (192, 196, 200), sides=8)
    pbm.rod((tx, ty, 0.99), (tx, ty, 0.998), 0.064, PAINT_T, tcol, sides=8)
# Jam jar with upright paintbrushes
pbm.rod((0.12, -0.64, 0.84), (0.12, -0.64, 0.96), 0.052, PAINT_T, (218, 224, 222), sides=8)
for dx, dy in ((-0.02, -0.01), (0.01, 0.02), (0.02, -0.02)):
    pbm.rod((0.12 + dx, -0.64 + dy, 0.92), (0.12 + dx * 1.9, -0.64 + dy * 1.9, 1.12), 0.008, PINE_T, (186, 134, 78), sides=5)
# Freshly painted rooster & whirligig propeller blades drying flat
carved_rooster(pbm, 0.12, 0.05, 0.84, scale=1.0, body_col=CREAM, comb_col=BARN_RED, tail_col=SKY_BLUE)
pbm.box((-0.02, 0.56, 0.84), (0.34, 0.64, 0.865), PAINT_T, SUN_YELLOW)
pbm.box((-0.06, 0.72, 0.84), (0.30, 0.80, 0.865), PAINT_T, BARN_RED)
pbm.solid((-0.44, -1.12, 0.0), (0.44, 1.12, 0.84))
pbench.occupies((-0.44, -1.12, 0.0), (0.44, 1.12, 1.15))
pbm.make()

# ---------------------------------------------------------------------------------------------------- lumber rack & offcut bin (NE corner)
lumb = bset('lumber rack', 6.38, -3.55, F, rel_deg=0, seed=14)
lum = lumb.mesh
for vy in (-0.95, 0.95):
    lum.box((-0.52, vy - 0.05, 0.0), (0.52, vy + 0.05, 1.98), TIMBER_T, (206, 196, 184))
    for sz in (0.42, 0.96, 1.50):
        lum.box((-0.50, vy - 0.04, sz - 0.04), (0.52, vy + 0.04, sz), PAINT_T, IRON)
for sz, count, col_b in ((0.42, 4, (204, 168, 122)), (0.96, 3, (186, 146, 98)), (1.50, 3, (220, 192, 146))):
    for k in range(count):
        lum.box((-0.44 + k * 0.14, -1.18, sz), (-0.33 + k * 0.14, 1.18, sz + 0.05), PINE_T, col_b)
lum.solid((-0.52, -1.18, 0.0), (0.52, 1.18, 1.98))
lumb.occupies((-0.52, -1.18, 0.0), (0.52, 1.18, 1.98))
lum.make()

# ---------------------------------------------------------------------------------------------------- chickens' nest boxes along the WEST wall!
nests = bset('chicken nest boxes', -6.58, -8.80, F, rel_deg=0, seed=20)
nm = nests.mesh
# Wooden legs raising the 2-tier 6-column nest box bank (12 cubbies total, 4.20 m long!)
for ly in (-2.05, 0.0, 2.05):
    nm.box((-0.40, ly - 0.04, 0.0), (0.38, ly + 0.04, 0.42), TIMBER_T, (188, 174, 158))
# Back, sloped hinged lid roof, bottom & middle floor shelves
nm.box((-0.42, -2.12, 0.42), (-0.36, 2.12, 1.48), PINE_T, (194, 166, 130))
nm.box((-0.42, -2.12, 0.42), (0.34, 2.12, 0.46), PINE_T, (198, 170, 134))
nm.box((-0.42, -2.12, 0.90), (0.34, 2.12, 0.94), PINE_T, (198, 170, 134))
# Sloped top lid keeping chickens from roosting on top
nm.face([(-0.42, -2.14, 1.54), (0.38, -2.14, 1.38), (0.38, 2.14, 1.38), (-0.42, 2.14, 1.54)], (0.2, 0, 0.98), PINE_T, (186, 154, 118), tile=1.4)
nm.box((-0.42, -2.14, 1.40), (0.38, 2.14, 1.54), PINE_T, (182, 150, 114))
# Front keeper lips & vertical cubby dividers (6 wide = 7 dividers)
for i in range(7):
    dy = -2.10 + i * 0.70
    nm.box((-0.38, dy - 0.025, 0.46), (0.34, dy + 0.025, 1.40), PINE_T, (206, 178, 140))
for tier_z in (0.46, 0.94):
    # Low front retention lip so straw & eggs stay inside
    nm.box((0.28, -2.12, tier_z), (0.34, 2.12, tier_z + 0.11), PINE_T, (184, 152, 112))
    # Wooden landing perch rail in front of each tier
    nm.rod((0.46, -2.12, tier_z + 0.03), (0.46, 2.12, tier_z + 0.03), 0.022, PINE_T, (214, 186, 144), sides=6)
    nm.box((0.32, -1.96, tier_z + 0.01), (0.48, -1.90, tier_z + 0.05), PINE_T, (184, 152, 112))
    nm.box((0.32, 1.90, tier_z + 0.01), (0.48, 1.96, tier_z + 0.05), PINE_T, (184, 152, 112))
    # Golden straw beds + speckled eggs in nearly every cubby
    for c_i in range(6):
        cy = -1.75 + c_i * 0.70
        nm.box((-0.32, cy - 0.30, tier_z + 0.01), (0.26, cy + 0.30, tier_z + 0.095), HAY_T, (242, 232, 198), tile=0.45)
        if (c_i + int(tier_z * 10)) % 5 != 0:
            for ex_i, (ox, oy, ec) in enumerate(((-0.04, -0.07, (242, 234, 214)), (0.04, 0.05, (214, 178, 138)), (-0.06, 0.10, (242, 234, 214)))):
                if ex_i < 2 or c_i % 2 == 0:
                    nm.rod((ox, cy + oy, tier_z + 0.095), (ox, cy + oy, tier_z + 0.145), 0.026, PAINT_T, ec, sides=7, end_radius=0.012)
# Galvanized poultry feeder & enamel waterer sitting beside the nest boxes
nm.rod((0.72, -1.45, 0.0), (0.72, -1.45, 0.06), 0.18, STEEL, (184, 188, 192), sides=10)
nm.rod((0.72, -1.45, 0.06), (0.72, -1.45, 0.34), 0.11, STEEL, (198, 202, 206), sides=10, end_radius=0.09)
nm.rod((0.72, -0.95, 0.0), (0.72, -0.95, 0.05), 0.16, PAINT_T, (216, 224, 228), sides=10)
nm.rod((0.72, -0.95, 0.05), (0.72, -0.95, 0.28), 0.10, PAINT_T, BARN_RED, sides=10)
nm.solid((-0.44, -2.14, 0.0), (0.50, 2.14, 1.54))
nests.occupies((-0.44, -2.14, 0.0), (0.88, 2.14, 1.54))
nm.make()

# ---------------------------------------------------------------------------------------------------- cast-iron potbelly stove & chopping block (NW corner!)
stove = bset('potbelly stove', -5.45, -3.75, F, rel_deg=0, seed=21)
svm = stove.mesh
# Dark sheet-metal hearth pad
svm.box((-0.62, -0.62, 0.0), (0.62, 0.62, 0.025), PAINT_T, (58, 58, 60))
# Four stubby cast-iron feet + potbelly stove body + glowing firebox slit
for fx in (-0.20, 0.20):
    for fy in (-0.20, 0.20):
        svm.box((fx - 0.04, fy - 0.04, 0.025), (fx + 0.04, fy + 0.04, 0.14), PAINT_T, IRON)
svm.rod((0.0, 0.0, 0.14), (0.0, 0.0, 0.34), 0.26, PAINT_T, IRON, sides=10, end_radius=0.31)
svm.rod((0.0, 0.0, 0.34), (0.0, 0.0, 0.78), 0.31, PAINT_T, IRON, sides=10, end_radius=0.23)
svm.rod((0.0, 0.0, 0.78), (0.0, 0.0, 0.92), 0.26, PAINT_T, IRON, sides=10)
# Warm glowing ember crack inside stove door
svm.box((0.23, -0.09, 0.34), (0.29, 0.09, 0.44), PAINT_T, (238, 114, 34), light=1.7)
# Black stovepipe rising straight up through the ceiling + cast-iron ceiling collar ring
svm.rod((0.0, 0.0, 0.92), (0.0, 0.0, 2.66), 0.085, PAINT_T, IRON, sides=8)
svm.rod((0.0, 0.0, 2.52), (0.0, 0.0, 2.60), 0.16, PAINT_T, IRON, sides=10)
# Firewood crate beside stove + oak chopping block with hatchet
svm.box((-1.22, -0.45, 0.0), (-0.70, 0.35, 0.42), PINE_T, (176, 138, 96))
for ly in (-0.30, -0.10, 0.10, 0.26):
    svm.rod((-1.14, ly, 0.14), (-0.78, ly, 0.14), 0.055, TIMBER_T, (166, 124, 82), sides=6)
    svm.rod((-1.14, ly, 0.26), (-0.78, ly, 0.26), 0.052, TIMBER_T, (152, 112, 72), sides=6)
svm.rod((0.72, -0.25, 0.0), (0.72, -0.25, 0.54), 0.22, TIMBER_T, (192, 154, 108), sides=9)
svm.box((0.68, -0.29, 0.54), (0.80, -0.21, 0.64), STEEL, (112, 116, 122))
svm.rod((0.74, -0.25, 0.60), (0.94, -0.25, 0.84), 0.018, PINE_T, (186, 148, 98), sides=5)
svm.solid((-0.62, -0.62, 0.0), (0.62, 0.62, 1.05))
svm.solid((-1.22, -0.45, 0.0), (-0.70, 0.35, 0.44))
svm.solid((0.50, -0.47, 0.0), (0.94, -0.03, 0.56))
stove.occupies((-1.22, -0.62, 0.0), (0.95, 0.62, 2.20))
svm.make()

# ---------------------------------------------------------------------------------------------------- folk-art sales display shelf & writing desk (SW near door!)
disp = bset('display shelf', -4.20, -12.60, F, rel_deg=0, seed=22)
dm = disp.mesh
# Open-backed 3-tier rustic pine display rack showing finished painted roosters, horses & whirligigs
for lx in (-0.98, 0.98):
    for ly in (-0.28, 0.28):
        dm.box((lx - 0.035, ly - 0.035, 0.0), (lx + 0.035, ly + 0.035, 1.56), TIMBER_T, (196, 178, 154))
for sz in (0.18, 0.68, 1.18):
    dm.box((-1.00, -0.30, sz), (1.00, 0.30, sz + 0.045), PINE_T, (212, 180, 136))
# Lower shelf (0.225): 2 painted horses + 1 rooster
carved_horse(dm, -0.58, 0.0, 0.225, scale=1.08, col_body=CHESTNUT)
carved_horse(dm, 0.05, 0.0, 0.225, scale=1.05, col_body=DAPPLE)
carved_rooster(dm, 0.62, 0.0, 0.225, scale=1.05, body_col=CREAM, comb_col=BARN_RED, tail_col=FOREST)
# Middle shelf (0.725): 3 bright painted roosters
carved_rooster(dm, -0.62, 0.0, 0.725, scale=1.05, body_col=SUN_YELLOW, comb_col=BARN_RED, tail_col=IRON)
carved_rooster(dm, -0.02, 0.0, 0.725, scale=1.10, body_col=CREAM, comb_col=BARN_RED, tail_col=SKY_BLUE)
carved_rooster(dm, 0.58, 0.0, 0.725, scale=1.02, body_col=DAPPLE, comb_col=BARN_RED, tail_col=FOREST)
# Top shelf (1.225): 2 folk-art whirligigs & a lantern
whirligig(dm, -0.54, 0.0, 1.225, post_h=0.40, body_col=BARN_RED, prop_col=CREAM)
whirligig(dm, 0.14, 0.0, 1.225, post_h=0.44, body_col=FOREST, prop_col=SUN_YELLOW)
storm_lantern(dm, 0.72, 0.0, 1.225, hanging=False)
dm.solid((-1.02, -0.32, 0.0), (1.02, 0.32, 1.56))
disp.occupies((-1.02, -0.32, 0.0), (1.02, 0.32, 1.68))
dm.make()

# Old walnut sales desk with steel cash box & open order ledger (SW corner beside door)
desk = bset('sales desk', -5.75, -13.95, F, rel_deg=0, seed=23)
dkm = desk.mesh
dkm.box((-0.78, -0.40, 0.70), (0.78, 0.40, 0.75), TIMBER_T, (176, 134, 96))
for lx in (-0.70, 0.70):
    for ly in (-0.32, 0.32):
        dkm.box((lx - 0.04, ly - 0.04, 0.0), (lx + 0.04, ly + 0.04, 0.70), TIMBER_T, (152, 114, 80))
dkm.box((-0.72, -0.36, 0.54), (-0.28, 0.34, 0.70), TIMBER_T, (162, 122, 86))
# Steel cash box (NOT till 2369 — keeps alike recipe at 0!)
dkm.box((-0.56, -0.14, 0.75), (-0.24, 0.12, 0.87), PAINT_T, (64, 88, 72))
dkm.box((-0.44, -0.14, 0.81), (-0.36, -0.12, 0.84), STEEL, BRASS)
# Open order ledger + pencil
dkm.box((0.02, -0.18, 0.75), (0.46, 0.14, 0.775), PAINT_T, CREAM)
dkm.rod((0.54, -0.08, 0.76), (0.64, 0.12, 0.76), 0.008, PAINT_T, SUN_YELLOW, sides=5)
dkm.solid((-0.80, -0.42, 0.0), (0.80, 0.42, 0.75))
desk.occupies((-0.80, -0.42, 0.0), (0.80, 0.42, 0.90))
dkm.make()

# ---------------------------------------------------------------------------------------------------- back tool wall under the hay loft (v = -2.30)
tools = bset('back tool wall', 0.0, -2.32, F, rel_deg=0, seed=24)
tm = tools.mesh
# Pegboard/pine tool panel mounted on the back partition wall
tm.box((-2.20, -0.04, 0.95), (2.20, 0.02, 2.38), PINE_T, (176, 142, 102))
# Hand saws hanging cleanly on pegs
for sx in (-1.75, -1.35):
    tm.box((sx - 0.06, -0.07, 1.92), (sx + 0.06, -0.04, 2.08), TIMBER_T, (164, 114, 68))
    tm.box((sx - 0.04, -0.065, 1.38), (sx + 0.05, -0.05, 1.92), STEEL, (194, 198, 202))
# Wooden clamps & squares
for cx in (-0.92, -0.68, -0.44):
    tm.box((cx - 0.02, -0.08, 1.48), (cx + 0.02, -0.04, 2.04), TIMBER_T, (196, 160, 112))
    tm.box((cx - 0.08, -0.08, 1.98), (cx + 0.08, -0.04, 2.04), PAINT_T, IRON)
    tm.box((cx - 0.08, -0.08, 1.56), (cx + 0.08, -0.04, 1.62), PAINT_T, IRON)
# Small offcuts & wood billet storage table against back wall
tm.box((-2.05, -0.78, 0.0), (2.05, -0.04, 0.72), PINE_T, (192, 158, 116), solid=True)
tm.box((-1.65, -0.64, 0.72), (-1.10, -0.22, 0.94), TIMBER_T, (196, 158, 112))
tm.box((-0.90, -0.62, 0.72), (-0.42, -0.24, 0.88), PINE_T, (214, 182, 134))
carved_horse(tm, 0.45, -0.38, 0.72, scale=1.18, col_body=DAPPLE)
carved_rooster(tm, 1.18, -0.38, 0.72, scale=1.15, body_col=SUN_YELLOW, comb_col=BARN_RED, tail_col=FOREST)
# Swept sawdust pile near back table
tm.rod((-0.15, -1.18, 0.0), (-0.15, -1.18, 0.045), 0.54, SAWDUST_T, (212, 194, 158), sides=10, end_radius=0.14)
tm.solid((-2.05, -0.80, 0.0), (2.05, 0.02, 0.85))
tools.occupies((-2.05, -0.82, 0.0), (2.05, 0.02, 2.40))
tm.make()

# Interior wall signs with dark wooden backing boxes (no invisible backs!)
def hang_uv(name, u, v, z, rel_deg, tex, w, h):
    s = bset('sign ' + name, u, v, z, rel_deg=rel_deg, seed=30)
    s.mesh.box((-w / 2 - 0.02, -0.018, -h / 2 - 0.02), (w / 2 + 0.02, 0.02, h / 2 + 0.02), TIMBER_T, (156, 132, 108))
    s.mesh.face([(-w / 2, -0.024, -h / 2), (w / 2, -0.024, -h / 2), (w / 2, -0.024, h / 2), (-w / 2, -0.024, h / 2)],
                (0, -1, 0), tex, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# Clear, unblocked sightlines for every sign!
hang_uv('chalk', -3.70, V1 - 0.07, 1.92, 0, CHALK_T, 1.64, 0.82)
hang_uv('patterns', 4.10, V1 - 0.07, 1.72, 0, PATTERN_T, 0.92, 0.92)
hang_uv('calendar', -6.96, -12.60, 1.56, -90, CAL_T, 0.62, 0.62)
hang_uv('rules', 2.20, -10.50, 1.96, -90, RULES_T, 0.62, 0.31)   # mounted on inner West face of east timber post

# ---------------------------------------------------------------------------------------------------- organic sawdust mounds & drifts on the floor
dust = bset('sawdust scatter', 0, 0, F, seed=40)
dm2 = dust.mesh
for du, dv, r0, r1, h, col_d in (
    (1.42, -9.55, 0.72, 0.24, 0.042, (206, 186, 148)),
    (2.38, -8.85, 0.56, 0.16, 0.024, (192, 172, 136)),
    (5.12, -6.95, 0.66, 0.20, 0.032, (200, 180, 142)),
    (5.18, -5.85, 0.48, 0.14, 0.018, (188, 168, 132)),
    (-4.72, -4.05, 0.52, 0.16, 0.026, (196, 176, 138)),
    (0.10, -3.55, 0.62, 0.20, 0.028, (202, 182, 144)),
    (5.28, -12.95, 0.44, 0.12, 0.015, (184, 164, 128)),
):
    dm2.rod((du, dv, 0.0), (du, dv, h), r0, SAWDUST_T, col_d, sides=12, end_radius=r1)
dust.mesh.make()

# ---------------------------------------------------------------------------------------------------- people (1992 Whetstone locals via [Shop.] + [Crowd.])
# Using rural/country models NOT in crowd.UNIFORMS or WORK_CLOTHES!
# Clerk: model 158 (rural farmer in overalls/flannel) near the SW display shelf & sales desk
CLERK_UV = (-3.95, -11.45)
PAY_UV = (-2.65, -12.60)
# Customer walking graph (clear wide aisles >= 0.9 m around every bench, post & band saw!)
# Node 1 is Outside South Door, Nodes 2..8 inside, Exits hidden around the SE corner out of sight from inside!
NODES_UV = [
    (0.0, -16.80),    # 1 outside south main door
    (0.0, -13.60),    # 2 just inside south door
    (-1.40, -12.60),  # 3 beside display shelf
    (-2.65, -12.60),  # 4 pay / checkout spot
    (0.0, -11.40),    # 5 central nave (south of band saw)
    (-0.20, -6.60),   # 6 near back bench / ladder
    (3.45, -8.30),    # 7 near band saw & carving bench
    (3.45, -11.90),   # 8 near sunny paint bench
]
LINKS = '1-2,2-3,3-4,2-5,5-6,2-8,8-7,7-6'
EXITS_UV = [(9.50, -16.80), (11.20, -16.80)]   # hidden past the SE barn corner, blocked from interior sight!
SPOTS = [(3, 270), (7, 90), (8, 90), (6, 0)]   # look at display, workbench, paint bench, back tools

BARN_WORLD_ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0])) + DEG
turn = lambda h: (h + BARN_WORLD_ANGLE) % 360


def node_s(u, v):
    return '%.2f,%.2f,%.2f' % tuple(world_pt(u, v, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*world_pt(U0, V0, -0.4), *world_pt(U1, V1, 9.5))
p.zone_numbers = 'Rotation=%.3f' % (BARN_WORLD_ANGLE % 360)
p.ini = '''[Indoor.BarnWorkshop]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.BarnWorkshop]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,45
Clerk=158, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %.0f
''' % (
    box, BARN_WORLD_ANGLE % 360, node_s(0.0, -9.0),
    *world_pt(*CLERK_UV, F + 1.0), turn(180),
    node_s(*EXITS_UV[0]), node_s(*EXITS_UV[1]),
    '\n'.join('Node%d=%s' % (i + 1, node_s(*q)) for i, q in enumerate(NODES_UV)),
    LINKS,
    '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)),
    turn(270),
)

# 2 locals browsing / resting (well clear of every customer link!)
CROWD = [
    (198, (3.85, -6.50), 90, 'COP_AMBIENT, Copbrowse_loop'),   # neighbour admiring the carving workbench & tractor seat
    (133, (-4.35, -7.80), 270, 'PED, IDLE_stance'),            # farmer looking at the chickens' nest boxes
]
p.ini += '\n[Crowd.BarnWorkshop]\nRadius=45\nCenter=%s\n' % node_s(0.0, -9.0) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *world_pt(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD)
)

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = world_pt(0.0, -17.20, 0.4)
# South main double barn doorway opening (inset 3 cm inside the 2.41 x 2.19 door leaves per Place.door spec!)
p.opening((-S_OPEN_HALF + 0.03, -15.00, F), (S_OPEN_HALF - 0.03, -14.62, F + 2.155), axis=1, degrees=DEG, around=buv(0, 0, 0))
# East side door opening (inset 3 cm inside the 0.95 x 1.92 'panel_low' leaf!)
p.opening((7.05, E_DOOR_V0 + 0.03, F), (7.50, E_DOOR_V1 - 0.03, F + 1.885), axis=0, degrees=DEG, around=buv(0, 0, 0))
# East side window opening (thin plane at actual wall thickness so steep diagonal rays match!)
p.opening((7.20, E_WIN_V0 - 0.02, E_WIN_Z0 - 0.02), (7.32, E_WIN_V1 + 0.02, E_WIN_Z1 + 0.02), axis=0, degrees=DEG, around=buv(0, 0, 0))
# Open South hayloft arch & high clerestory window slits (THIN wall-plane boxes so steep upward rays cross BOTH planes!)
p.opening((-2.15, -14.90, 3.45), (2.15, -14.70, 7.05), axis=1, degrees=DEG, around=buv(0, 0, 0))
p.opening((-2.54, -12.82, 6.18), (-2.46, -7.65, 7.02), axis=0, degrees=DEG, around=buv(0, 0, 0))
p.opening((2.46, -12.82, 6.18), (2.54, -7.65, 7.02), axis=0, degrees=DEG, around=buv(0, 0, 0))
p.opening((-2.54, -5.20, 5.88), (-2.46, -1.90, 7.30), axis=0, degrees=DEG, around=buv(0, 0, 0))
p.opening((2.46, -5.20, 5.88), (2.54, -1.90, 7.30), axis=0, degrees=DEG, around=buv(0, 0, 0))

p.goals = {name: world_pt(u, v, F + 0.25) for name, (u, v) in {
    'inside south door': (0.0, -13.20),
    'east door inside': (6.10, -11.15),
    'east door outside': (8.80, -11.15),
    'band saw': (1.10, -9.60),
    'carving workbench': (4.20, -6.50),
    'paint bench': (4.40, -13.00),
    'nest boxes': (-5.00, -8.80),
    'potbelly stove': (-4.20, -4.60),
    'display shelf': (-3.20, -11.60),
    'sales desk': (-5.40, -12.60),
    'hay loft ladder': (-1.24, -8.60),
    'back tool wall': (0.0, -4.00),
}.items()}

EYES = [world_pt(u, v, F + 1.65) for u, v in (
    (0.0, -13.4), (0.0, -10.5), (0.0, -6.5), (0.0, -4.0),
    (-3.2, -11.4), (-4.6, -8.6), (-4.0, -4.8),
    (3.6, -12.0), (3.8, -8.5), (3.8, -5.8),
    (5.8, -11.2), (-2.8, -9.0),
)]


def look(u0, v0, z0, u1, v1, z1, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), world_pt(u0, v0, z0), world_pt(u1, v1, z1), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look(0.0, -31.5, 2.5, 0.0, -14.8, 2.8, (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look(0.0, -8.6, 20.0, 0.0, -8.4, 0.0, (1280, 800), 56, cut=B.position[2] + 3.05)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look(0.0, -13.25, 1.78, 0.2, -3.8, 2.75, (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look(4.8, -4.2, 2.05, -2.5, -11.5, 1.25, (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    west_view = look(-2.55, -11.4, 1.85, -5.4, -7.8, 1.15, (1280, 800), 80)
    west_view.save(os.path.join(folder, 'west_side.png'))
    east_view = look(2.6, -13.5, 1.85, 5.2, -6.5, 1.2, (1280, 800), 78)
    east_view.save(os.path.join(folder, 'east_side.png'))
    chalk_view = look(-3.4, -6.6, 1.85, -3.7, -2.2, 1.90, (1280, 800), 68)
    chalk_view.save(os.path.join(folder, 'chalk_wall.png'))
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
