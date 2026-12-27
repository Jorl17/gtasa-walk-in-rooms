"""Port of San Fierro - Shed 4 Customs in Easter Basin (gen_whouse01_sfse).

A working 1992 harbour customs inspection shed occupying the east side of the red-brick dockside warehouse next to the
harbour gate: olive-painted corrugated steel interior walls, bare steel roof trusses and I-beam columns, a worn concrete
floor with a faded yellow customs clearance lane and STOP stencil, a long timber-and-steel inspection bench piled with
opened slatted shipping crates, numbered seized-curiosities shelves (Lots 01-09, including one tagged pink yard flamingo
held for lack of permit), a steel-and-glass box office with twin typewriters, rubber stamps, filing cabinets and a
service pass-through window, a platform freight weigh scale with dial, a sniffer dog's wicker basket by the office door,
tall sodium-yellow high-bay pendant lamps, and officers and drivers arguing over papers.

Both green cargo doorways (south street entry and east wharf entry) have real swinging double steel doors, and all eight
arched brick windows inside the shed are cut cleanly to match the exterior of gen_whouse01_sfse.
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

p = Place('CustomsShedSF', 'gen_whouse01_sfse', (-1680, -24), 102560, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Building local frame (rotated ~225 deg relative to world axes):
# Outer footprint: x = -15.477 .. +12.078, y = -9.023 .. +9.578, flat roof tarmac at z = 2.83.
# Ground airport_14b_sfse across the building footprint is z = -2.922 .. -2.898 (local).
# F = -2.84 is >= 5.8 cm higher than every face under the shed and only an 8 cm step from the yard.
F = -2.84
CEIL = 2.40                     # 5.24 m clear height under bare steel trusses
XW, XE = -1.80, 11.62           # 13.42 m wide (west is an olive-steel partition wall closing off the rest of the warehouse)
YS, YN = -8.58, 9.12            # 17.70 m deep

OUT_S, OUT_E, OUT_N = -9.023, 12.078, 9.578
DOOR_TOP = -0.477
DOOR_S = (-1.094, 1.398)        # south street cargo opening (center 0.152, 2.492 m wide)
DOOR_E = (5.352, 7.852)         # east wharf cargo opening (center 6.602, 2.500 m wide)
DOOR_S_C = (DOOR_S[0] + DOOR_S[1]) / 2
DOOR_E_C = (DOOR_E[0] + DOOR_E[1]) / 2
JAMB = 0.015

# Exact arch window dimensions measured from ws_oldwarehouse10 UVs
SILL, SPRING, ARCH_TOP = -2.567, -1.710, -1.147
RISE = ARCH_TOP - SPRING
SOUTH_WINS = ((4.758, 6.460), (8.178, 9.880))
EAST_WINS = ((-6.695, -4.993), (-3.276, -1.573), (2.251, 3.955))
NORTH_WINS = ((-0.905, 0.797), (4.628, 6.330), (8.048, 9.750))
WINDOWS = [('S', *w) for w in SOUTH_WINS] + [('E', *w) for w in EAST_WINS] + [('N', *w) for w in NORTH_WINS]
WALL = {'S': (1, OUT_S, YS), 'E': (0, OUT_E, XE), 'N': (1, OUT_N, YN)}

# Double steel door spans (each leaf 0.95 x 2.10 m, 2 mm center gap, wall opening 3 cm inside each hinge)
DS_H0, DS_H1 = DOOR_S_C - 0.952, DOOR_S_C + 0.952
DE_H0, DE_H1 = DOOR_E_C - 0.952, DOOR_E_C + 0.952
DOOR_H = F + 2.07

# Glass box office footprint (north-west corner, incorporates north window -0.905..0.797!)
OFF_X0, OFF_X1 = XW, 3.50
OFF_Y0, OFF_Y1 = 4.65, YN
OFF_H = F + 2.90                # built-in steel-and-glass box with open truss space above it
OFF_DOOR_X0, OFF_DOOR_X1 = 2.20, 3.15
OFF_PASS_X0, OFF_PASS_X1 = -0.55, 1.55

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def worn(img, seed, amount=1.0):
    rng = np.random.default_rng(seed)
    a = np.asarray(img.convert('RGB'), float)
    h, w = a.shape[:2]
    stains = np.asarray(Image.fromarray(rng.integers(0, 255, (8, 8), np.uint8)).resize((w, h), Image.BICUBIC), float)
    a = a + (stains[..., None] - 128) * 0.11 * amount + rng.normal(0, 3.2 * amount, (h, w, 1))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def sign_tex(name, size, bg, lines, border=None, seed=1, face='arialbd', amount=0.8, pad=0.82):
    w, h = size
    img = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((6, 6, w - 7, h - 7), outline=border, width=max(3, h // 28))
    for y, text, tall, col in lines:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > pad * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=col, anchor='mm')
    return p.texture(name, worn(img, seed, amount))


# Palette
OLIVE_DARK = (62, 72, 54)
OLIVE_MID = (86, 98, 72)
STEEL_DARK = (54, 58, 60)
STEEL_MID = (92, 98, 96)
STEEL_LT = (158, 162, 158)
RUST = (138, 72, 46)
YELLOW = (212, 172, 54)
YELLOW_DIM = (182, 148, 52)
CREAM = (232, 224, 200)
INK = (32, 34, 32)
BRASS = (186, 152, 72)
WOOD_BENCH = (146, 114, 78)
WOOD_CRATE = (180, 148, 102)
DOOR_GREEN = (56, 86, 68)
RED_TAG = (176, 46, 40)
SODIUM = (255, 200, 96)
WIN_RED = (146, 72, 54)

# Reused textures from the building archive
p.texture('cs_green_dr', like=('genwhse_sfse', 'ws_whousedoor1'), plain=True)
p.texture('cs_brick', like=('genwhse_sfse', 'ws_oldwarehouse1'), plain=True)

# 1. Olive painted corrugated steel wall panels
rng = np.random.default_rng(101)
ow = np.full((256, 256, 3), (96, 108, 82), float)
for x in range(0, 256, 32):
    ow[:, x:x + 2] -= 26
    ow[:, x + 2:x + 4] += 10
    ow[:, x + 15:x + 17] -= 8
# Subtle vertical dock grime near bottom & top
grad = np.linspace(1.06, 0.80, 256)[:, None, None]
ow *= grad
ow += rng.normal(0, 4.0, (256, 256, 1))
OLIVE_T = p.texture('cs_olive', worn(Image.fromarray(ow.clip(0, 255).astype(np.uint8)), 102, 0.85), plain=True)

# 2. Worn poured industrial concrete floor (NOT checked!)
cc = np.full((256, 256, 3), (118, 117, 112), float)
dc = ImageDraw.Draw(Image.fromarray(cc.astype(np.uint8)))
cc_img = Image.fromarray(cc.astype(np.uint8))
dc = ImageDraw.Draw(cc_img)
for g in (0, 128):
    dc.line((0, g, 255, g), fill=(86, 85, 82), width=2)
    dc.line((g, 0, g, 255), fill=(86, 85, 82), width=2)
# Subtle oil stain patches & aggregate noise
c_arr = np.asarray(cc_img, float)
st = np.asarray(Image.fromarray(rng.integers(0, 255, (10, 10), np.uint8)).resize((256, 256), Image.BICUBIC), float)
c_arr += (st[..., None] - 128) * 0.16 + rng.normal(0, 6.0, (256, 256, 1))
CONC_T = p.texture('cs_conc', Image.fromarray(c_arr.clip(0, 255).astype(np.uint8)), plain=True)

# 3. Dark galvanized corrugated roof deck (ceiling)
rf = np.full((128, 128, 3), (78, 82, 78), float)
for x in range(0, 128, 16):
    rf[:, x:x + 8] += 12
    rf[:, x + 8:x + 16] -= 10
rf += rng.normal(0, 3.5, (128, 128, 1))
ROOF_T = p.texture('cs_roof', Image.fromarray(rf.clip(0, 255).astype(np.uint8)), plain=True)

# 4. Painted dark steel / girder texture + separate dark iron truss texture
sm = np.full((128, 128, 3), (156, 160, 158), float)
sm += rng.normal(0, 5.0, (128, 128, 1))
STEEL_T = p.texture('cs_steel', worn(Image.fromarray(sm.clip(0, 255).astype(np.uint8)), 103, 0.7), plain=True)
tr = np.full((128, 128, 3), (128, 124, 118), float)
tr += rng.normal(0, 6.0, (128, 128, 1))
TRUSS_T = p.texture('cs_truss', worn(Image.fromarray(tr.clip(0, 255).astype(np.uint8)), 120, 0.9), plain=True)

# 5. Scarred timber plank (inspection bench, shipping crates, pallets)
pl = np.full((256, 256, 3), (178, 144, 98), float)
for y in range(0, 256, 32):
    shade = rng.uniform(-16, 16)
    pl[y:y + 32, :] += shade
    pl[y:y + 2, :] -= 46
    for _ in range(4):
        gy = y + int(rng.integers(3, 29))
        pl[gy:gy + 1, :] -= rng.uniform(6, 14)
pl += rng.normal(0, 4.5, (256, 256, 1))
PLANK_T = p.texture('cs_plank', Image.fromarray(pl.clip(0, 255).astype(np.uint8)), plain=True)

# 6. Plain off-white / tintable smooth surface for crisp props & lamps
pw = np.full((64, 64, 3), (236, 234, 228), float) + rng.normal(0, 2.5, (64, 64, 1))
PAINT_T = p.texture('cs_paint', Image.fromarray(pw.clip(0, 255).astype(np.uint8)), plain=True)

# 7. Shipping crate stencil panel
crate_img = Image.new('RGB', (256, 256), (176, 142, 94))
dcr = ImageDraw.Draw(crate_img)
for y in range(0, 256, 32):
    dcr.line((0, y, 255, y), fill=(116, 88, 54), width=3)
dcr.rectangle((10, 10, 245, 245), outline=(126, 96, 60), width=12)
dcr.line((18, 18, 238, 238), fill=(126, 96, 60), width=10)
dcr.rectangle((48, 76, 208, 178), outline=(44, 40, 34), width=4)
dcr.text((128, 102), 'PORT OF SF', font=font(24, 'arialbd'), fill=(36, 34, 30), anchor='mm')
dcr.text((128, 134), 'REF 4412-B', font=font(20, 'arialbd'), fill=(142, 42, 34), anchor='mm')
dcr.text((128, 160), 'HOLD - INSPECT', font=font(16, 'arialbd'), fill=(36, 34, 30), anchor='mm')
CRATE_T = p.texture('cs_crate', worn(crate_img, 104, 0.9))

# 8. Floor stencil right inside South door
st_img = Image.new('RGB', (512, 256), (118, 117, 112))
dst = ImageDraw.Draw(st_img)
dst.rectangle((8, 8, 503, 247), outline=YELLOW, width=10)
dst.text((256, 92), 'STOP', font=font(96, 'arialbd'), fill=YELLOW, anchor='mm')
dst.text((256, 188), 'DECLARE ALL CARGO', font=font(38, 'arialbd'), fill=YELLOW, anchor='mm')
STENCIL_T = p.texture('cs_stencil', worn(st_img, 105, 1.3))

# 9. Freight scale circular dial (0 - 500 KG)
dl = Image.new('RGB', (256, 256), (232, 224, 202))
ddl = ImageDraw.Draw(dl)
ddl.ellipse((8, 8, 247, 247), outline=(42, 44, 42), width=10)
ddl.ellipse((22, 22, 233, 233), outline=(72, 74, 70), width=2)
for k in range(25):
    ang = math.radians(-220 + k * (260 / 24))
    r0 = 86 if k % 4 == 0 else 96
    ddl.line((128 + r0 * math.cos(ang), 128 + r0 * math.sin(ang),
              128 + 106 * math.cos(ang), 128 + 106 * math.sin(ang)),
             fill=INK, width=4 if k % 4 == 0 else 2)
ddl.text((128, 76), 'WEIGHT', font=font(18, 'arialbd'), fill=INK, anchor='mm')
ddl.text((128, 186), 'KG', font=font(24, 'arialbd'), fill=RED_TAG, anchor='mm')
ddl.text((66, 178), '0', font=font(18, 'arialbd'), fill=INK, anchor='mm')
ddl.text((128, 52), '250', font=font(18, 'arialbd'), fill=INK, anchor='mm')
ddl.text((190, 178), '500', font=font(18, 'arialbd'), fill=INK, anchor='mm')
# Red pointer needle near 180 kg
pa = math.radians(-128)
ddl.line((128, 128, 128 + 92 * math.cos(pa), 128 + 92 * math.sin(pa)), fill=RED_TAG, width=5)
ddl.ellipse((118, 118, 138, 138), fill=INK)
DIAL_T = p.texture('cs_dial', worn(dl, 106, 0.5))

# 10. Shelf bay header signs & exterior signs & office notices
sign_tex('cs_sign_s', (512, 128), OLIVE_DARK,
         [(0.38, 'CUSTOMS - SHED 4', 0.44, CREAM),
          (0.76, 'HARBOUR INSPECTION BAY', 0.22, YELLOW)],
         border=YELLOW, seed=107, amount=1.0)
sign_tex('cs_sign_e', (512, 128), OLIVE_DARK,
         [(0.38, 'WHARF GATE 4', 0.44, CREAM),
          (0.76, 'REPORT TO OFFICE DESK', 0.22, YELLOW)],
         border=YELLOW, seed=108, amount=1.0)
sign_tex('cs_lots_a', (1024, 128), (36, 40, 34),
         [(0.52, '01          SEIZED GOODS          02                    03', 0.50, YELLOW)],
         border=YELLOW_DIM, seed=109, amount=0.6, pad=0.86)
sign_tex('cs_lots_b', (1024, 128), (36, 40, 34),
         [(0.52, '04          EVIDENCE HOLD         05                    06', 0.50, YELLOW)],
         border=YELLOW_DIM, seed=110, amount=0.6, pad=0.86)
sign_tex('cs_lots_c', (1024, 128), (36, 40, 34),
         [(0.52, '07          MARITIME HOLD         08                    09', 0.50, YELLOW)],
         border=YELLOW_DIM, seed=111, amount=0.6, pad=0.86)
sign_tex('cs_pass_hdr', (512, 64), OLIVE_DARK,
         [(0.52, 'DECLARATIONS  &  RELEASE PAPERS', 0.44, CREAM)],
         border=YELLOW, seed=112, amount=0.6, pad=0.84)
sign_tex('cs_k9', (256, 128), (44, 48, 38),
         [(0.34, 'K-9 ON DUTY', 0.24, YELLOW),
          (0.70, 'DO NOT DISTURB', 0.18, CREAM)],
         border=YELLOW, seed=113, amount=0.7, pad=0.76)

# 11. Office noticeboard + SF harbour radar map + August 1992 calendar
nb = Image.new('RGB', (512, 256), (138, 108, 72))
dnb = ImageDraw.Draw(nb)
dnb.rectangle((0, 0, 511, 255), outline=(66, 54, 40), width=10)
# Pinned paper 1: Tariff notice
dnb.rectangle((22, 22, 168, 228), fill=(234, 226, 204), outline=(120, 114, 98), width=2)
dnb.text((95, 44), 'NOTICE', font=font(20, 'arialbd'), fill=RED_TAG, anchor='mm')
dnb.text((95, 76), 'All manifests in', font=font(14, 'arial'), fill=INK, anchor='mm')
dnb.text((95, 98), 'triplicate before', font=font(14, 'arial'), fill=INK, anchor='mm')
dnb.text((95, 120), 'unloading begins.', font=font(14, 'arial'), fill=INK, anchor='mm')
dnb.text((95, 162), 'NO EXCEPTIONS', font=font(14, 'arialbd'), fill=RED_TAG, anchor='mm')
dnb.text((95, 198), 'Harbour Master', font=font(13, 'arialbd'), fill=OLIVE_DARK, anchor='mm')
# Pinned paper 2: August 1992 calendar
dnb.rectangle((190, 22, 344, 212), fill=(238, 234, 222), outline=(120, 114, 98), width=2)
dnb.rectangle((190, 22, 344, 62), fill=OLIVE_DARK)
dnb.text((267, 42), 'AUG 1992', font=font(20, 'arialbd'), fill=CREAM, anchor='mm')
for r in range(5):
    for c in range(7):
        num = r * 7 + c - 4
        if 1 <= num <= 31:
            x, y = 204 + c * 21, 80 + r * 24
            if num == 19:
                dnb.ellipse((x - 9, y - 9, x + 9, y + 9), outline=RED_TAG, width=2)
            dnb.text((x, y), str(num), font=font(11, 'arialbd'), fill=INK, anchor='mm')
# Pinned paper 3: Seized stamp card
dnb.rectangle((364, 30, 490, 196), fill=(232, 224, 196), outline=(120, 114, 98), width=2)
dnb.text((427, 56), 'LOT 03-B', font=font(16, 'arialbd'), fill=INK, anchor='mm')
dnb.text((427, 86), 'FLAMINGO', font=font(15, 'arialbd'), fill=INK, anchor='mm')
dnb.text((427, 108), '(PLASTIC)', font=font(13, 'arial'), fill=INK, anchor='mm')
dnb.rectangle((378, 130, 476, 170), outline=RED_TAG, width=3)
dnb.text((427, 150), 'NO PERMIT', font=font(15, 'arialbd'), fill=RED_TAG, anchor='mm')
NOTICE_T = p.texture('cs_notice', worn(nb, 114, 0.6))

# San Fierro harbour map (from real game radar!)
MAP_T = p.texture('cs_sfmap', pictures.state_map((-2400, -550), (-1250, 600), (512, 512)))

# ---------------------------------------------------------------------------------------------------- cut gen_whouse01_sfse
def arch(s0, s1, sill=SILL, spring=SPRING, rise=RISE):
    c, r = (s0 + s1) / 2, (s1 - s0) / 2
    return [(s0, sill), (s1, sill)] + [(c + r * math.cos(a), spring + rise * math.sin(a)) for a in np.linspace(0, math.pi, 9)]


def rect(s0, s1, z0, z1):
    return [(s0, z0), (s1, z0), (s1, z1), (s0, z1)]


def cut_away(poly, hole, side):
    out, rest = [], poly
    mid = np.mean(hole, 0)
    for a, b in zip(hole, hole[1:] + hole[:1]):
        a, b = np.array(a), np.array(b)
        n = np.array((b[1] - a[1], a[0] - b[0]))
        if n @ (a - mid) < 0:
            n = -n
        d = rest[:, (side, 2)] @ n - a @ n
        if (d <= 1e-7).all():
            continue
        inside, outside = [], []
        for i in range(len(rest)):
            j = (i + 1) % len(rest)
            if d[i] <= 1e-7:
                inside.append(rest[i])
            if d[i] >= -1e-7:
                outside.append(rest[i])
            if (d[i] > 1e-7 and d[j] < -1e-7) or (d[i] < -1e-7 and d[j] > 1e-7):
                q = rest[i] + (rest[j] - rest[i]) * d[i] / (d[i] - d[j])
                inside.append(q)
                outside.append(q)
        if len(outside) >= 3:
            out.append(np.array(outside))
        rest = np.array(inside)
        if len(rest) < 3:
            break
    return out


def pierce(part, axis, low, high, hole):
    side = 1 - axis
    cols = [part.v, part.uv] + [np.asarray(a, float) for a in (part.normal, part.day, part.night) if a is not None]
    table = np.hstack(cols)
    v, t, mat = [], [], []
    for f, m in zip(part.t, part.mat):
        poly = table[f]
        near = poly[:, axis].min() >= low and poly[:, axis].max() <= high
        for piece in cut_away(poly, hole, side) if near else [poly]:
            base = len(v)
            v.extend(piece)
            for k in range(1, len(piece) - 1):
                t.append((base, base + k, base + k + 1))
                mat.append(m)
    v, index = np.unique(np.round(np.array(v), 5), axis=0, return_inverse=True)
    t = index.reshape(-1)[np.array(t)]
    area = np.linalg.norm(np.cross(v[t[:, 1], :3] - v[t[:, 0], :3], v[t[:, 2], :3] - v[t[:, 0], :3]), axis=1)
    t, mat = t[area > 1e-6], np.array(mat)[area > 1e-6]
    o, out = 5, []
    for extra, width in ((part.normal, 3), (part.day, 4), (part.night, 4)):
        out.append(None if extra is None else v[:, o:o + width])
        o += width * (extra is not None)
    byte = lambda a: None if a is None else np.clip(np.round(a), 0, 255).astype(np.uint8)
    new = dff.Part(v[:, :3], t, mat, part.materials, v[:, 3:5], out[0], byte(out[1]), byte(out[2]),
                   part.name, cut._effects(part.extension), part.flags)
    new.render = part.render
    return new


DOORS_CUT = {'S': rect(*DOOR_S, -3.10, DOOR_TOP), 'E': rect(*DOOR_E, -3.10, DOOR_TOP)}


def holes(wall, inset=0.0):
    dr = [rect(DOORS_CUT[wall][0][0] + inset, DOORS_CUT[wall][1][0] - inset, F, DOOR_TOP)] if wall in DOORS_CUT else []
    return [arch(a, b) for w, a, b in WINDOWS if w == wall] + dr


def open_building():
    parts = list(B.parts)
    solid = cut.collision(B.collision, (XW + 0.02, YS + 0.02, F - 0.30), (XE - 0.02, YN - 0.02, CEIL + 0.15))
    for wall, (axis, outer, inner) in WALL.items():
        for hole in holes(wall):
            lo, hi = sorted((outer - 0.65 * np.sign(inner - outer), inner + 0.15 * np.sign(inner - outer)))
            parts = [pierce(q, axis, lo, hi, hole) for q in parts]
            s, z = np.array(hole).T
            low, high = [0, 0, float(z.min())], [0, 0, float(z.max())]
            low[axis], high[axis] = float(lo), float(hi)
            low[1 - axis], high[1 - axis] = float(s.min()), float(s.max())
            solid = cut.collision(solid, low, high)
    solid.name, solid.model = B.collision.name, B.collision.model
    p.change_building(parts, solid)


open_building()
B = p.building


# ---------------------------------------------------------------------------------------------------- geometry helpers
def pt_wall(wall, s, z, depth):
    axis, outer, inner = WALL[wall]
    q = [0.0, 0.0, z]
    q[axis] = outer + depth * np.sign(inner - outer)
    q[1 - axis] = s
    return np.array(q)


def inward(wall):
    axis, outer, inner = WALL[wall]
    n = np.zeros(3)
    n[axis] = np.sign(inner - outer)
    return n


def pieces_of(span, z0, z1, cut_holes):
    polys = [np.array([(span[0], 0, z0), (span[1], 0, z0), (span[1], 0, z1), (span[0], 0, z1)], float)]
    for hole in cut_holes:
        polys = [q for poly in polys for q in cut_away(poly, hole, 0)]
    return polys


# ---------------------------------------------------------------------------------------------------- shell, trusses, doors, windows
shell = sets.Set(p, 'shed shell', (0, 0, 0), 270, 0)
m = shell.mesh
sets.glass(p)
gl = sets.Set(p, 'shed glass', (0, 0, 0), 270, 0)
gm = gl.mesh


def wbox(low, high, tex=PAINT_T, col=(255, 255, 255), solid=False, **kw):
    m.box(low, high, tex, col, solid=solid, **kw)


def wrod(a, b, r, tex=STEEL_T, col=STEEL_DARK, sides=6, **kw):
    m.rod(a, b, r, tex, col, sides=sides, **kw)


# Concrete floor slab (solid) + extended door thresholds meeting the outside concrete
m.face([(XW, YS, F), (XE, YS, F), (XE, YN, F), (XW, YN, F)], (0, 0, 1), CONC_T, (255, 255, 255), 3.6)
m.face([(DOOR_S[0], OUT_S - 0.02, F), (DOOR_S[1], OUT_S - 0.02, F), (DOOR_S[1], YS, F), (DOOR_S[0], YS, F)],
       (0, 0, 1), CONC_T, (238, 236, 228), 2.5)
m.face([(XE, DOOR_E[0], F), (OUT_E + 0.02, DOOR_E[0], F), (OUT_E + 0.02, DOOR_E[1], F), (XE, DOOR_E[1], F)],
       (0, 0, 1), CONC_T, (238, 236, 228), 2.5)
m.solid((XW, YS, F - 0.14), (XE, YN, F))
m.solid((DOOR_S[0], OUT_S - 0.02, F - 0.14), (DOOR_S[1], YS, F))
m.solid((XE, DOOR_E[0], F - 0.14), (OUT_E + 0.02, DOOR_E[1], F))

# Corrugated galvanized metal ceiling deck
m.face([(XW, YS, CEIL), (XE, YS, CEIL), (XE, YN, CEIL), (XW, YN, CEIL)], (0, 0, -1), ROOF_T, (255, 255, 255), 2.8, light=0.95)
m.solid((XW, YS, CEIL), (XE, YN, CEIL + 0.08))

# Painted yellow customs clearance lines & STOP stencil on concrete floor
def stripe(x0, y0, x1, y1, col=YELLOW_DIM):
    m.face([(x0, y0, F + 0.005), (x1, y0, F + 0.005), (x1, y1, F + 0.005), (x0, y1, F + 0.005)],
           (0, 0, 1), PAINT_T, col, 1.0, light=1.05)


# Main clearance lane lines guiding drivers from South door up past the inspection bench and east to Wharf door
stripe(-0.62, YS + 0.10, -0.50, 3.85)
stripe(1.62, YS + 0.10, 1.74, 2.75)
stripe(1.62, 2.75, XE - 0.12, 2.87)
stripe(-0.62, 3.73, 1.95, 3.85)
stripe(3.92, 4.05, XE - 0.12, 4.17)
# Dashed center guide ticks along the south-to-north lane
for dy in np.arange(-4.2, 2.6, 1.2):
    stripe(0.50, dy, 0.62, dy + 0.55)
# Diagonal bay box around the weigh scale pad
stripe(2.05, -4.35, 3.55, -4.25)
stripe(2.05, -2.85, 3.55, -2.75)
stripe(2.05, -4.35, 2.15, -2.75)
stripe(3.45, -4.35, 3.55, -2.75)
# STOP - DECLARE ALL CARGO floor stencil right inside South door
m.face([(-0.42, -6.95, F + 0.006), (1.52, -6.95, F + 0.006), (1.52, -5.95, F + 0.006), (-0.42, -5.95, F + 0.006)],
       (0, 0, 1), STENCIL_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.02)

# Exterior walls (floor-to-ceiling olive painted corrugated steel, single finish — no wainscot+plaster!)
for wall, (axis, outer, inner) in WALL.items():
    span = (XW, XE) if wall in ('S', 'N') else (YS, YN)
    depth = abs(inner - outer)
    for poly in pieces_of(span, F, CEIL, holes(wall, JAMB)):
        q = [pt_wall(wall, s, z, depth) for s, _, z in poly]
        m.face(q, inward(wall), OLIVE_T, (255, 255, 255), 2.4)
        # Outward-facing backing 2 cm into the brick so oblique views through windows never hit a backface
        qb = [pt_wall(wall, s, z, depth - 0.02) for s, _, z in poly][::-1]
        m.face(qb, -inward(wall), 'cs_brick', (220, 210, 200), 2.4)
    # Dark steel floor kickband / base rail along solid stretches
    bounds = sorted((min(s for s, _ in h), max(s for s, _ in h), min(z for _, z in h), max(z for _, z in h)) for h in holes(wall, JAMB))
    at = span[0]
    for a, b, z0, z1 in bounds + [(span[1], span[1], F, F)]:
        if a - at > 0.03:
            lo, hi = pt_wall(wall, at, F, depth), pt_wall(wall, a, F + 0.14, depth + 0.025)
            wbox(np.minimum(lo, hi), np.maximum(lo, hi), STEEL_T, STEEL_DARK)
        at = max(at, b)

# West interior partition wall (olive painted corrugated steel floor-to-ceiling, closing off the rest of the warehouse)
m.face([(XW, YS, F), (XW, YN, F), (XW, YN, CEIL), (XW, YS, CEIL)], (1, 0, 0), OLIVE_T, (250, 250, 245), 2.4)
m.face([(XW - 0.08, YN, F), (XW - 0.08, YS, F), (XW - 0.08, YS, CEIL), (XW - 0.08, YN, CEIL)], (-1, 0, 0), STEEL_T, STEEL_DARK, 2.4)
m.solid((XW - 0.08, YS, F), (XW, YN, CEIL))
wbox((XW, YS, F), (XW + 0.03, YN, F + 0.14), STEEL_T, STEEL_DARK)

# Wall collisions for S, E, N around openings
for wall, (axis, outer, inner) in WALL.items():
    span = (XW, XE) if wall in ('S', 'N') else (YS, YN)
    depth = abs(inner - outer)

    def wall_col(a, b, z0, z1):
        if b - a > 0.01 and z1 - z0 > 0.01:
            lo, hi = pt_wall(wall, a, z0, 0.02), pt_wall(wall, b, z1, depth)
            m.solid(np.minimum(lo, hi), np.maximum(lo, hi))

    bounds = sorted((min(s for s, _ in h), max(s for s, _ in h), min(z for _, z in h), max(z for _, z in h)) for h in holes(wall))
    at = span[0]
    for a, b, z0, z1 in bounds:
        wall_col(at, a, F, CEIL)
        wall_col(a, b, F, z0)
        wall_col(a, b, z1, CEIL)
        at = b
    wall_col(at, span[1], F, CEIL)

# Rebuilt green plank reveals & infill around the two double steel cargo doors
def green_infill(wall, s0, s1, z0, z1, depth=0.40):
    axis, outer, inner = WALL[wall]
    lo, hi = pt_wall(wall, s0, z0, depth - 0.06), pt_wall(wall, s1, z1, depth + 0.06)
    wbox(np.minimum(lo, hi), np.maximum(lo, hi), 'cs_green_dr', (235, 235, 228), solid=True)


def door_reveal(wall, a, b, open0, open1):
    axis, outer, inner = WALL[wall]
    depth = abs(inner - outer)
    # Infill flanking panels + top transom above the 2.07 m steel doors
    green_infill(wall, a + JAMB, open0, F, DOOR_TOP, 0.42)
    green_infill(wall, open1, b - JAMB, F, DOOR_TOP, 0.42)
    green_infill(wall, open0, open1, DOOR_H, DOOR_TOP, 0.42)
    # Steel jamb trim frame on inside edge
    for s0, s1, z0, z1 in ((a - 0.06, a + JAMB, F, DOOR_TOP + 0.07),
                           (b - JAMB, b + 0.06, F, DOOR_TOP + 0.07),
                           (a + JAMB, b - JAMB, DOOR_TOP, DOOR_TOP + 0.07)):
        lo, hi = pt_wall(wall, s0, z0, depth - 0.02), pt_wall(wall, s1, z1, depth + 0.035)
        wbox(np.minimum(lo, hi), np.maximum(lo, hi), STEEL_T, DOOR_GREEN)
    # Subtle header beam inside
    lo, hi = pt_wall(wall, open0 - 0.03, DOOR_H, depth - 0.14), pt_wall(wall, open1 + 0.03, DOOR_H + 0.05, depth + 0.02)
    wbox(np.minimum(lo, hi), np.maximum(lo, hi), STEEL_T, STEEL_DARK)


door_reveal('S', DOOR_S[0], DOOR_S[1], DS_H0 + 0.03, DS_H1 - 0.03)
door_reveal('E', DOOR_E[0], DOOR_E[1], DE_H0 + 0.03, DE_H1 - 0.03)

# Arched brick window frames, mullions, sills and clear glass panes
for wall, s0, s1 in WINDOWS:
    axis, outer, inner = WALL[wall]
    depth = abs(inner - outer)
    c, r = (s0 + s1) / 2, (s1 - s0) / 2
    pane_d = 0.18
    # Outer brick reveal (bottom sill, vertical sides, curved arch ring)
    lo, hi = pt_wall(wall, s0 - 0.04, SILL - 0.05, 0.0), pt_wall(wall, s1 + 0.04, SILL, depth + 0.04)
    wbox(np.minimum(lo, hi), np.maximum(lo, hi), STEEL_T, (112, 114, 112))
    # Red wooden frame matching exterior ws_oldwarehouse10
    for u0, u1 in ((s0, s0 + 0.055), (s1 - 0.055, s1), (c - 0.028, c + 0.028)):
        top_z = ARCH_TOP if abs(u0 - c) < 0.05 else SPRING
        lo, hi = pt_wall(wall, u0, SILL, pane_d - 0.04), pt_wall(wall, u1, top_z, pane_d + 0.04)
        wbox(np.minimum(lo, hi), np.maximum(lo, hi), PAINT_T, WIN_RED)
    for z0, z1 in ((SILL, SILL + 0.05), (SILL + 0.43, SILL + 0.475), (SPRING - 0.025, SPRING + 0.025)):
        lo, hi = pt_wall(wall, s0, z0, pane_d - 0.04), pt_wall(wall, s1, z1, pane_d + 0.04)
        wbox(np.minimum(lo, hi), np.maximum(lo, hi), PAINT_T, WIN_RED)
    # Arch ring segments
    angs = np.linspace(0, math.pi, 9)
    for a0, a1 in zip(angs[:-1], angs[1:]):
        p0 = pt_wall(wall, c + r * math.cos(a0), SPRING + RISE * math.sin(a0), pane_d)
        p1 = pt_wall(wall, c + r * math.cos(a1), SPRING + RISE * math.sin(a1), pane_d)
        wrod(p0, p1, 0.04, PAINT_T, WIN_RED, sides=6)
    # Reveal brick sides + curved brick arch soffit closing the wall thickness
    for edge in (s0, s1):
        lo, hi = pt_wall(wall, edge - 0.015, SILL, 0.0), pt_wall(wall, edge + 0.015, SPRING, depth)
        wbox(np.minimum(lo, hi), np.maximum(lo, hi), 'cs_brick', (235, 225, 215))
    for a0, a1 in zip(angs[:-1], angs[1:]):
        s_a, z_a = c + r * math.cos(a0), SPRING + RISE * math.sin(a0)
        s_b, z_b = c + r * math.cos(a1), SPRING + RISE * math.sin(a1)
        q_arch = [pt_wall(wall, s_a, z_a, 0.0), pt_wall(wall, s_b, z_b, 0.0),
                  pt_wall(wall, s_b, z_b, depth), pt_wall(wall, s_a, z_a, depth)]
        an = pt_wall(wall, c, SPRING, 0.0) - pt_wall(wall, (s_a + s_b) / 2, (z_a + z_b) / 2, 0.0)
        an /= max(np.linalg.norm(an), 1e-6)
        m.face(q_arch, an, 'cs_brick', (225, 214, 204), 2.0)
        m.face(q_arch[::-1], -an, 'cs_brick', (225, 214, 204), 2.0)
    # Clear glass pane (vertical)
    q = [pt_wall(wall, s0 + 0.03, SILL + 0.03, pane_d),
         pt_wall(wall, s1 - 0.03, SILL + 0.03, pane_d),
         pt_wall(wall, s1 - 0.03, SPRING + RISE * 0.88, pane_d),
         pt_wall(wall, s0 + 0.03, SPRING + RISE * 0.88, pane_d)]
    gm.face(q, inward(wall), 'a51_glass', (214, 226, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    lo, hi = pt_wall(wall, s0, SILL, pane_d - 0.02), pt_wall(wall, s1, ARCH_TOP, pane_d + 0.02)
    gm.solid(np.minimum(lo, hi), np.maximum(lo, hi))

# Bare steel I-beam columns & roof trusses (classic 1992 harbour warehouse!)
def ibeam_v(x, y, z0, z1, col=STEEL_DARK):
    wbox((x - 0.11, y - 0.11, z0), (x + 0.11, y + 0.11, z1), TRUSS_T, col, skip='Z')
    wbox((x - 0.14, y - 0.14, z0), (x + 0.14, y + 0.14, z0 + 0.06), TRUSS_T, RUST)


for y in (-8.42, -4.05, 0.35, 4.65):
    ibeam_v(XW + 0.12, y, F, CEIL)
for y in (-8.42, -4.15, 0.35, 4.65):
    ibeam_v(XE - 0.12, y, F, CEIL)
for x in (3.55, 7.20):
    ibeam_v(x, YN - 0.12, F, CEIL)

# 4 heavy riveted E-W roof girders / trusses with diagonal struts
for ty in (-6.00, -1.75, 2.50, 6.60):
    wbox((XW, ty - 0.08, 2.18), (XE, ty + 0.08, 2.34), TRUSS_T, STEEL_DARK)     # top chord
    wbox((XW, ty - 0.08, 1.62), (XE, ty + 0.08, 1.72), TRUSS_T, STEEL_DARK)     # bottom chord
    xs = np.linspace(XW + 0.25, XE - 0.25, 9)
    for x0, x1 in zip(xs[:-1], xs[1:]):
        wrod((x0, ty, 1.70), (x0, ty, 2.20), 0.032, TRUSS_T, STEEL_MID, sides=4)
        wrod((x0, ty, 1.70), (x1, ty, 2.20), 0.026, TRUSS_T, STEEL_MID, sides=4)
    wrod((xs[-1], ty, 1.70), (xs[-1], ty, 2.20), 0.032, TRUSS_T, STEEL_MID, sides=4)
# Longitudinal N-S purlins under roof deck
for px in (-0.2, 3.0, 6.2, 9.4):
    wbox((px - 0.05, YS, 2.30), (px + 0.05, YN, 2.40), TRUSS_T, STEEL_MID)

# Tall sodium-yellow high-bay pendant lamps (6 in a clean 2x3 grid!)
for lx in (1.45, 7.80):
    for ly in (-4.80, -0.40, 4.10):
        # Skip hanging straight into the glass box office roof? Office roof ends at y=4.65 -> all 6 hang clear!
        if lx < 3.6 and ly > 3.6:
            # Place directly above the dog basket & office entry lane
            lx_use, ly_use = 5.45, 6.30
        else:
            lx_use, ly_use = lx, ly
        wrod((lx_use, ly_use, CEIL), (lx_use, ly_use, 1.24), 0.022, STEEL_T, STEEL_DARK, sides=6)
        # Wide industrial enamelled reflector dome
        m.rod((lx_use, ly_use, 1.18), (lx_use, ly_use, 1.28), 0.26, STEEL_T, OLIVE_DARK, sides=10, end_radius=0.09)
        m.rod((lx_use, ly_use, 1.04), (lx_use, ly_use, 1.18), 0.36, STEEL_T, OLIVE_DARK, sides=10, end_radius=0.26)
        # Glowing sodium-yellow lamp bulb & diffuser core
        m.rod((lx_use, ly_use, 0.96), (lx_use, ly_use, 1.06), 0.16, PAINT_T, SODIUM, sides=8, end_radius=0.09)
        m.box((lx_use - 0.11, ly_use - 0.11, 0.92), (lx_use + 0.11, ly_use + 0.11, 0.97), PAINT_T, (255, 224, 140), light=2.4)

# Exterior signs above South and East cargo doors
def ext_sign(x, y, z, w, h, facing, tex):
    # Thin metal sign board standing 4 cm proud of brick
    n = np.array(facing, float)
    right = np.cross((0, 0, 1), n)
    c = np.array((x, y, z), float)
    corners = [c - right * w / 2 - np.array((0, 0, h / 2)),
               c + right * w / 2 - np.array((0, 0, h / 2)),
               c + right * w / 2 + np.array((0, 0, h / 2)),
               c - right * w / 2 + np.array((0, 0, h / 2))]
    # Back plate
    d = 0.035
    back = [q - n * d for q in corners]
    m.face([q + n * 0.005 for q in corners], n, tex, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    m.face(back[::-1], -n, STEEL_T, OLIVE_DARK)
    for i in range(4):
        j = (i + 1) % 4
        side_n = np.cross(corners[j] - corners[i], -n)
        side_n /= max(np.linalg.norm(side_n), 1e-6)
        m.face([corners[i], corners[j], back[j], back[i]], side_n, STEEL_T, OLIVE_DARK)


ext_sign(DOOR_S_C, OUT_S - 0.05, 0.08, 2.85, 0.68, (0, -1, 0), 'cs_sign_s')
ext_sign(OUT_E + 0.05, DOOR_E_C, 0.08, 2.85, 0.68, (1, 0, 0), 'cs_sign_e')

m.make()

# Real swinging double steel doors on South and East entries + office door
p.door('steel', (DS_H0, OUT_S + 0.42, F), degrees=0, limits=(-90, 90))
p.door('steel', (DS_H1, OUT_S + 0.42, F), degrees=180, limits=(-90, 90))
p.door('steel', (OUT_E - 0.42, DE_H0, F), degrees=90, limits=(-90, 90))
p.door('steel', (OUT_E - 0.42, DE_H1, F), degrees=270, limits=(-90, 90))
p.door('office', (OFF_DOOR_X1, OFF_Y0, F), degrees=180, limits=(-90, 90))


# ---------------------------------------------------------------------------------------------------- glass box office
off = sets.Set(p, 'customs office', (0, 0, 0), 270, 10)
om = off.mesh


def obox(low, high, tex=PAINT_T, col=(255, 255, 255), solid=False, **kw):
    om.box(low, high, tex, col, solid=solid, **kw)


def orod(a, b, r, tex=STEEL_T, col=STEEL_DARK, sides=6, **kw):
    om.rod(a, b, r, tex, col, sides=sides, **kw)


KNEE_Z = F + 1.00
PASS_TOP = F + 1.92
# Office flat roof deck & fascia edge (visible from the main shed floor!)
obox((OFF_X0, OFF_Y0 - 0.06, OFF_H - 0.14), (OFF_X1 + 0.06, OFF_Y1, OFF_H), TRUSS_T, OLIVE_DARK, solid=True)
om.face([(OFF_X0, OFF_Y0, OFF_H - 0.145), (OFF_X1, OFF_Y0, OFF_H - 0.145),
         (OFF_X1, OFF_Y1, OFF_H - 0.145), (OFF_X0, OFF_Y1, OFF_H - 0.145)],
        (0, 0, -1), PAINT_T, (218, 216, 204), 2.0, light=1.12)
# Overhead office fluorescent fixture
obox((-0.30, 6.20, OFF_H - 0.22), (1.35, 6.52, OFF_H - 0.14), STEEL_T, STEEL_LT)
obox((-0.26, 6.24, OFF_H - 0.25), (1.31, 6.48, OFF_H - 0.22), PAINT_T, (242, 246, 232), light=1.85)

# South office wall (y = OFF_Y0): olive steel knee wall, steel mullions, glass panes, service pass-through, door opening!
# Knee wall left of door (x = OFF_X0 .. OFF_DOOR_X0) and right of door (x = OFF_DOOR_X1 .. OFF_X1)
obox((OFF_X0, OFF_Y0 - 0.05, F), (OFF_DOOR_X0, OFF_Y0 + 0.05, KNEE_Z), OLIVE_T, (240, 242, 232), solid=True)
obox((OFF_DOOR_X1, OFF_Y0 - 0.05, F), (OFF_X1, OFF_Y0 + 0.05, KNEE_Z), OLIVE_T, (240, 242, 232), solid=True)
# Service pass-through ledge (drivers lay papers here!)
obox((OFF_PASS_X0 - 0.06, OFF_Y0 - 0.26, KNEE_Z), (OFF_PASS_X1 + 0.06, OFF_Y0 + 0.24, KNEE_Z + 0.045), PLANK_T, (214, 186, 144), solid=True)
# Vertical dark-olive steel mullions on south wall (placed clear outside the 0.95 m door opening!)
for mx in (OFF_X0 + 0.04, OFF_PASS_X0, OFF_PASS_X1, OFF_DOOR_X0 - 0.04, OFF_DOOR_X1 + 0.04, OFF_X1 - 0.04):
    obox((mx - 0.035, OFF_Y0 - 0.055, F), (mx + 0.035, OFF_Y0 + 0.055, OFF_H - 0.14), TRUSS_T, STEEL_DARK, solid=True)
# Transom bar above office door & pass-through
obox((OFF_DOOR_X0, OFF_Y0 - 0.05, DOOR_H), (OFF_DOOR_X1, OFF_Y0 + 0.05, OFF_H - 0.14), OLIVE_T, (240, 242, 232), solid=True)
obox((OFF_PASS_X0, OFF_Y0 - 0.05, PASS_TOP), (OFF_PASS_X1, OFF_Y0 + 0.05, OFF_H - 0.14), STEEL_T, OLIVE_DARK, solid=True)
# Pass-through sign above window
om.face([(OFF_PASS_X0 + 0.10, OFF_Y0 - 0.06, PASS_TOP + 0.14), (OFF_PASS_X1 - 0.10, OFF_Y0 - 0.06, PASS_TOP + 0.14),
         (OFF_PASS_X1 - 0.10, OFF_Y0 - 0.06, PASS_TOP + 0.42), (OFF_PASS_X0 + 0.10, OFF_Y0 - 0.06, PASS_TOP + 0.42)],
        (0, -1, 0), 'cs_pass_hdr', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.05)

# Clear glass panes on south office wall (leaving pass-through x = -0.55..1.55 OPEN for talking & papers!)
for gx0, gx1, gz0, gz1 in ((OFF_X0 + 0.07, OFF_PASS_X0 - 0.03, KNEE_Z, OFF_H - 0.14),
                           (OFF_PASS_X1 + 0.03, OFF_DOOR_X0 - 0.03, KNEE_Z, OFF_H - 0.14),
                           (OFF_DOOR_X1 + 0.03, OFF_X1 - 0.07, KNEE_Z, OFF_H - 0.14)):
    if gx1 - gx0 > 0.08:
        gm.face([(gx0, OFF_Y0, gz0), (gx1, OFF_Y0, gz0), (gx1, OFF_Y0, gz1), (gx0, OFF_Y0, gz1)],
                (0, -1, 0), 'a51_glass', (214, 226, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
        gm.solid((gx0, OFF_Y0 - 0.02, gz0), (gx1, OFF_Y0 + 0.02, gz1))

# East office wall (x = OFF_X1): knee wall + mullions + clear glass panes
obox((OFF_X1 - 0.05, OFF_Y0, F), (OFF_X1 + 0.05, OFF_Y1, KNEE_Z), OLIVE_T, (240, 242, 232), solid=True)
for my in (OFF_Y0 + 0.04, 6.15, 7.65, OFF_Y1 - 0.04):
    obox((OFF_X1 - 0.055, my - 0.035, F), (OFF_X1 + 0.055, my + 0.035, OFF_H - 0.14), STEEL_T, STEEL_DARK, solid=True)
obox((OFF_X1 - 0.05, OFF_Y0, OFF_H - 0.24), (OFF_X1 + 0.05, OFF_Y1, OFF_H - 0.14), STEEL_T, STEEL_DARK)
for gy0, gy1 in ((OFF_Y0 + 0.07, 6.12), (6.18, 7.62), (7.68, OFF_Y1 - 0.07)):
    gm.face([(OFF_X1, gy0, KNEE_Z), (OFF_X1, gy1, KNEE_Z), (OFF_X1, gy1, OFF_H - 0.24), (OFF_X1, gy0, OFF_H - 0.24)],
            (1, 0, 0), 'a51_glass', (214, 226, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    gm.solid((OFF_X1 - 0.02, gy0, KNEE_Z), (OFF_X1 + 0.02, gy1, OFF_H - 0.24))

# Small K-9 sign mounted cleanly on the east steel knee-wall right above the sniffer dog's basket
om.face([(OFF_X1 + 0.056, 5.20, F + 0.52), (OFF_X1 + 0.056, 5.84, F + 0.52),
         (OFF_X1 + 0.056, 5.84, F + 0.84), (OFF_X1 + 0.056, 5.20, F + 0.84)],
        (1, 0, 0), 'cs_k9', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.05)


# Typewriter helper (1992 mechanical/electric office typewriter with typed manifest paper!)
def typewriter(cx, cy, z, rot=0.0):
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)

    def tw_box(x0, y0, z0, x1, y1, z1, tex, col):
        pts = [(cx + x * ca - y * sa, cy + x * sa + y * ca, z + zz)
               for x, y, zz in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                                (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
        xs = [q[0] for q in pts]
        ys = [q[1] for q in pts]
        zs = [q[2] for q in pts]
        obox((min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs)), tex, col)

    tw_box(-0.20, -0.17, 0.0, 0.20, 0.14, 0.075, STEEL_T, (64, 68, 66))        # chassis base
    tw_box(-0.18, -0.16, 0.075, 0.18, -0.02, 0.105, PAINT_T, (42, 44, 44))    # keyboard bank
    tw_box(-0.16, 0.02, 0.075, 0.16, 0.14, 0.155, STEEL_T, (78, 84, 78))      # carriage body
    tw_box(-0.22, 0.05, 0.155, 0.22, 0.11, 0.20, PAINT_T, (28, 30, 30))       # rubber platen roller
    tw_box(-0.11, 0.08, 0.18, 0.11, 0.095, 0.34, PAINT_T, (242, 238, 224))    # manifest sheet sticking out!
    tw_box(-0.14, -0.12, 0.105, 0.14, -0.06, 0.118, PAINT_T, (186, 184, 174)) # keycap rows


# Main office desk (Desk 1: facing south toward pass-through window!)
D1_X, D1_Y = 0.50, 6.28
obox((D1_X - 1.05, D1_Y - 0.42, F + 0.70), (D1_X + 1.05, D1_Y + 0.42, F + 0.745), PLANK_T, (206, 188, 152))
obox((D1_X - 1.02, D1_Y - 0.40, F), (D1_X - 0.56, D1_Y + 0.40, F + 0.70), STEEL_T, OLIVE_DARK)
obox((D1_X + 0.56, D1_Y - 0.40, F), (D1_X + 1.02, D1_Y + 0.40, F + 0.70), STEEL_T, OLIVE_DARK)
obox((D1_X - 0.56, D1_Y - 0.40, F + 0.18), (D1_X + 0.56, D1_Y - 0.36, F + 0.70), STEEL_T, OLIVE_MID)
om.solid((D1_X - 1.05, D1_Y - 0.42, F), (D1_X + 1.05, D1_Y + 0.42, F + 1.12))
# Drawer pulls on north face (clerk side)
for dz in (F + 0.22, F + 0.44, F + 0.60):
    obox((D1_X - 0.88, D1_Y + 0.40, dz), (D1_X - 0.70, D1_Y + 0.42, dz + 0.025), STEEL_T, STEEL_LT)
    obox((D1_X + 0.70, D1_Y + 0.40, dz), (D1_X + 0.88, D1_Y + 0.42, dz + 0.025), STEEL_T, STEEL_LT)
# Typewriter, ink pads, rubber stamps, stacked papers, lamp on Desk 1
typewriter(D1_X - 0.38, D1_Y + 0.04, F + 0.745)
# Red & blue ink pads + rubber stamps
obox((D1_X + 0.16, D1_Y - 0.18, F + 0.745), (D1_X + 0.30, D1_Y - 0.06, F + 0.77), STEEL_T, RED_TAG)
obox((D1_X + 0.33, D1_Y - 0.18, F + 0.745), (D1_X + 0.47, D1_Y - 0.06, F + 0.77), STEEL_T, (44, 68, 128))
for sx, col in ((D1_X + 0.18, WOOD_BENCH), (D1_X + 0.25, WOOD_BENCH), (D1_X + 0.36, (124, 72, 48))):
    orod((sx, D1_Y + 0.05, F + 0.745), (sx, D1_Y + 0.05, F + 0.805), 0.016, PLANK_T, col, sides=6)
    obox((sx - 0.032, D1_Y + 0.025, F + 0.745), (sx + 0.032, D1_Y + 0.075, F + 0.768), STEEL_T, STEEL_DARK)
# Stacked manifest paper trays
for i in range(4):
    obox((D1_X + 0.60, D1_Y - 0.20, F + 0.745 + i * 0.018), (D1_X + 0.90, D1_Y + 0.06, F + 0.76 + i * 0.018),
         PAINT_T, (236 - i * 8, 228 - i * 6, 206 - i * 4))
# Green banker's/steel desk lamp on Desk 1
orod((D1_X - 0.82, D1_Y - 0.18, F + 0.745), (D1_X - 0.82, D1_Y - 0.18, F + 0.775), 0.08, STEEL_T, BRASS, sides=8)
orod((D1_X - 0.82, D1_Y - 0.18, F + 0.775), (D1_X - 0.78, D1_Y - 0.12, F + 1.06), 0.014, STEEL_T, BRASS, sides=6)
obox((D1_X - 0.86, D1_Y - 0.18, F + 1.04), (D1_X - 0.66, D1_Y - 0.04, F + 1.11), PAINT_T, (48, 108, 72))

# Desk 2 (secondary clerk desk against East glass wall at x=2.85, y=7.35, facing west!)
D2_X, D2_Y = 2.90, 7.30
obox((D2_X - 0.42, D2_Y - 0.72, F + 0.70), (D2_X + 0.42, D2_Y + 0.72, F + 0.745), PLANK_T, (206, 188, 152), solid=True)
obox((D2_X - 0.40, D2_Y - 0.70, F), (D2_X + 0.40, D2_Y - 0.32, F + 0.70), STEEL_T, OLIVE_DARK, solid=True)
obox((D2_X - 0.40, D2_Y + 0.32, F), (D2_X + 0.40, D2_Y + 0.70, F + 0.70), STEEL_T, OLIVE_DARK, solid=True)
typewriter(D2_X + 0.02, D2_Y - 0.08, F + 0.745, rot=90)
obox((D2_X - 0.22, D2_Y + 0.30, F + 0.745), (D2_X + 0.20, D2_Y + 0.56, F + 0.83), PAINT_T, (230, 222, 198))

# Two 4-drawer olive-steel filing cabinets (cleanly flanking the North arched window -0.905..0.797!)
for fx in (-1.38, 2.96):
    obox((fx - 0.28, YN - 0.68, F), (fx + 0.28, YN - 0.02, F + 1.38), STEEL_T, OLIVE_MID, solid=True)
    for dz in (F + 0.08, F + 0.40, F + 0.72, F + 1.04):
        obox((fx - 0.25, YN - 0.70, dz), (fx + 0.25, YN - 0.68, dz + 0.28), STEEL_T, OLIVE_DARK)
        obox((fx - 0.06, YN - 0.72, dz + 0.14), (fx + 0.06, YN - 0.70, dz + 0.17), STEEL_T, BRASS)

# Wall noticeboard + SF harbour map inside the office on West wall
om.face([(XW + 0.02, 5.40, F + 1.15), (XW + 0.02, 6.90, F + 1.15),
         (XW + 0.02, 6.90, F + 1.90), (XW + 0.02, 5.40, F + 1.90)],
        (1, 0, 0), NOTICE_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.05)
om.face([(XW + 0.02, 7.15, F + 1.05), (XW + 0.02, 8.35, F + 1.05),
         (XW + 0.02, 8.35, F + 2.25), (XW + 0.02, 7.15, F + 2.25)],
        (1, 0, 0), MAP_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.05)

# Sniffer dog's wicker/plastic basket right outside the office's east knee-wall (x = 4.18, y = 5.55)!
DOG_X, DOG_Y = 4.18, 5.55
# Raised oval/rounded rectangular wicker rim
obox((DOG_X - 0.50, DOG_Y - 0.38, F), (DOG_X + 0.50, DOG_Y + 0.38, F + 0.07), PLANK_T, (154, 114, 68), solid=True)
obox((DOG_X - 0.50, DOG_Y - 0.38, F + 0.07), (DOG_X + 0.50, DOG_Y - 0.30, F + 0.24), PLANK_T, (166, 124, 74))
obox((DOG_X - 0.50, DOG_Y + 0.30, F + 0.07), (DOG_X + 0.50, DOG_Y + 0.38, F + 0.24), PLANK_T, (166, 124, 74))
obox((DOG_X - 0.50, DOG_Y - 0.30, F + 0.07), (DOG_X - 0.42, DOG_Y + 0.30, F + 0.24), PLANK_T, (166, 124, 74))
obox((DOG_X + 0.42, DOG_Y - 0.30, F + 0.07), (DOG_X + 0.50, DOG_Y + 0.30, F + 0.20), PLANK_T, (166, 124, 74))
# Folded olive wool blanket & chewed canvas dummy inside basket
obox((DOG_X - 0.40, DOG_Y - 0.28, F + 0.07), (DOG_X + 0.40, DOG_Y + 0.28, F + 0.14), PAINT_T, (94, 108, 76))
obox((DOG_X - 0.36, DOG_Y - 0.16, F + 0.14), (DOG_X - 0.04, DOG_Y + 0.14, F + 0.19), PAINT_T, (124, 92, 68))
orod((DOG_X + 0.12, DOG_Y - 0.08, F + 0.165), (DOG_X + 0.32, DOG_Y + 0.10, F + 0.165), 0.036, PAINT_T, (206, 184, 138), sides=6)
# Stainless water bowl beside basket
om.vessel((DOG_X + 0.32, DOG_Y - 0.62, F), 0.11, 0.14, 0.015, 0.07, STEEL_LT, (118, 152, 168))

# Office & shed waiting chairs + phone
off.mesh.make()
sets.telephone(p, (D1_X + 0.72, D1_Y + 0.22, F + 0.745), 180, (196, 186, 154), seed=12)

# Swivel office chairs (1714 front is -y; Set yaw = facing + 90 -> facing=270 points -y SOUTH, facing=0 points +x EAST!)
ch1 = sets.Set(p, 'office chair 1', (D1_X - 0.25, D1_Y + 0.90, F), 270, 13)
t1 = ch1.game(1714, 0, 0, 0)
ch1.mesh.solid((-0.34, -0.34, 0), (0.34, 0.34, 0.95))
ch1.mesh.make()

ch2 = sets.Set(p, 'office chair 2', (D2_X - 0.88, D2_Y - 0.02, F), 0, 14)
t2 = ch2.game(1714, 0, 0, 0)
ch2.mesh.solid((-0.34, -0.34, 0), (0.34, 0.34, 0.95))
ch2.mesh.make()

# Steel waiting chair on the open south wall east of the South door (1722 front is +y -> facing=270 points +y NORTH!)
wc = sets.Set(p, 'waiting chair', (3.35, -8.08, F), 270, 15)
tw = wc.game(1722, 0, 0, 0)
wc.mesh.solid((-0.32, -0.32, 0), (0.32, 0.32, 0.85))
wc.mesh.make()


# ---------------------------------------------------------------------------------------------------- inspection bench, scales, crates, curiosities shelves
prop = sets.Set(p, 'shed fixtures', (0, 0, 0), 270, 20)
pm = prop.mesh


def pbox(low, high, tex=PAINT_T, col=(255, 255, 255), solid=False, **kw):
    pm.box(low, high, tex, col, solid=solid, **kw)


def prod(a, b, r, tex=STEEL_T, col=STEEL_DARK, sides=8, **kw):
    pm.rod(a, b, r, tex, col, sides=sides, **kw)


# --- Long Inspection Bench (x = 4.65 .. 6.25, y = -4.20 .. +2.10, 6.3 m long x 1.6 m wide x 0.90 m tall!) ---
BX0, BX1, BY0, BY1 = 4.65, 6.25, -4.20, 2.10
BTOP = F + 0.90
pbox((BX0, BY0, BTOP - 0.06), (BX1, BY1, BTOP), PLANK_T, (218, 198, 168))
pbox((BX0 + 0.06, BY0 + 0.06, F + 0.24), (BX1 - 0.06, BY1 - 0.06, F + 0.28), STEEL_T, STEEL_MID)
for lx in (BX0 + 0.08, BX1 - 0.08):
    for ly in (BY0 + 0.12, -2.10, 0.0, BY1 - 0.12):
        pbox((lx - 0.045, ly - 0.045, F), (lx + 0.045, ly + 0.045, BTOP - 0.06), STEEL_T, OLIVE_DARK)
pm.solid((BX0, BY0, F), (BX1, BY1, BTOP))  # collision only (no white box!)

# Opened slatted wooden shipping crates on the bench
def open_crate(cx, cy, z, w, d, h, lid_side=1):
    t = 0.032
    pbox((cx - w / 2, cy - d / 2, z), (cx + w / 2, cy + d / 2, z + t), PLANK_T, (192, 160, 114))
    pbox((cx - w / 2, cy - d / 2, z + t), (cx + w / 2, cy - d / 2 + t, z + h), CRATE_T, (255, 255, 255),
         faces={'y': dict(texture=CRATE_T, fit=True)})
    pbox((cx - w / 2, cy + d / 2 - t, z + t), (cx + w / 2, cy + d / 2, z + h), CRATE_T, (255, 255, 255),
         faces={'y': dict(texture=CRATE_T, fit=True)})
    pbox((cx - w / 2, cy - d / 2 + t, z + t), (cx - w / 2 + t, cy + d / 2 - t, z + h), PLANK_T, (206, 174, 124))
    pbox((cx + w / 2 - t, cy - d / 2 + t, z + t), (cx + w / 2, cy + d / 2 - t, z + h), PLANK_T, (206, 174, 124))
    # Packing excelsior straw bed inside crate
    pbox((cx - w / 2 + t, cy - d / 2 + t, z + t), (cx + w / 2 - t, cy + d / 2 - t, z + h * 0.42), PAINT_T, (212, 190, 122))
    # Lid leaning against crate side
    lx = cx + lid_side * (w / 2 + 0.08)
    pbox((lx - 0.02, cy - d / 2, z), (lx + 0.02, cy + d / 2, z + h + 0.14), PLANK_T, (176, 144, 98))


# Crate 1 (south): rolled woven carpets & brass urns
open_crate(5.45, -3.15, BTOP, 0.96, 1.18, 0.36, lid_side=1)
for i, col in enumerate(((152, 56, 48), (64, 96, 120), (144, 114, 62))):
    prod((5.14 + i * 0.22, -3.55, BTOP + 0.22), (5.14 + i * 0.22, -2.65, BTOP + 0.22), 0.085, PAINT_T, col, sides=8)
# Red HOLD tag pinned on Crate 1
pbox((5.92, -3.30, BTOP + 0.20), (5.95, -3.14, BTOP + 0.33), PAINT_T, RED_TAG)

# Crate 2 (middle): seized 1992 boombox & taped cardboard electronics boxes
open_crate(5.45, -1.10, BTOP, 1.02, 1.10, 0.32, lid_side=-1)
pbox((5.10, -1.35, BTOP + 0.14), (5.68, -1.14, BTOP + 0.38), STEEL_T, (58, 60, 62))   # stereo boombox body
prod((5.22, -1.36, BTOP + 0.26), (5.22, -1.34, BTOP + 0.26), 0.08, PAINT_T, (32, 34, 34), sides=8)
prod((5.56, -1.36, BTOP + 0.26), (5.56, -1.34, BTOP + 0.26), 0.08, PAINT_T, (32, 34, 34), sides=8)
pbox((5.20, -1.27, BTOP + 0.38), (5.58, -1.23, BTOP + 0.44), STEEL_T, STEEL_LT)        # handle
pbox((5.15, -0.96, BTOP + 0.14), (5.76, -0.64, BTOP + 0.38), PLANK_T, (186, 152, 108)) # cardboard carton

# Crate 3 (north): terracotta amphora vases wrapped in straw
open_crate(5.45, 1.10, BTOP, 0.94, 1.08, 0.34, lid_side=1)
for vx, vy, vr, vh in ((5.24, 0.92, 0.11, 0.36), (5.62, 1.24, 0.10, 0.32)):
    prod((vx, vy, BTOP + 0.14), (vx, vy, BTOP + 0.14 + vh * 0.65), vr, PAINT_T, (182, 106, 72), sides=9, end_radius=vr * 1.18)
    prod((vx, vy, BTOP + 0.14 + vh * 0.65), (vx, vy, BTOP + 0.14 + vh), vr * 0.52, PAINT_T, (172, 98, 66), sides=8)

# Benchtop parcel scale, clipboard, crowbar, mug on the bench front edge
pbox((4.82, -0.25, BTOP), (5.26, 0.15, BTOP + 0.12), STEEL_T, OLIVE_MID)
pbox((4.86, -0.21, BTOP + 0.12), (5.22, 0.11, BTOP + 0.145), STEEL_T, STEEL_LT)        # steel weighing pan
pbox((4.86, -0.26, BTOP + 0.14), (5.22, -0.18, BTOP + 0.34), STEEL_T, OLIVE_DARK)
pm.face([(4.90, -0.264, BTOP + 0.16), (5.18, -0.264, BTOP + 0.16),
         (5.18, -0.264, BTOP + 0.32), (4.90, -0.264, BTOP + 0.32)],
        (0, -1, 0), DIAL_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.05)
# Steel crowbar lying beside Crate 2
prod((4.88, -2.18, BTOP + 0.02), (5.32, -1.92, BTOP + 0.02), 0.014, STEEL_T, (124, 48, 42), sides=6)
# Clipboard with manifest sheet
pbox((4.80, -2.50, BTOP), (5.04, -2.20, BTOP + 0.014), PLANK_T, (132, 98, 64))
pbox((4.82, -2.47, BTOP + 0.014), (5.02, -2.22, BTOP + 0.020), PAINT_T, (238, 234, 222))
# Under-bench cargo boxes & tool chest
for uy in (-3.65, -2.50, -0.95, 0.45, 1.45):
    pbox((4.85, uy - 0.36, F + 0.28), (5.95, uy + 0.36, F + 0.72), PLANK_T, (176, 144, 100))
pbox((4.95, -1.78, F + 0.28), (5.55, -1.42, F + 0.54), STEEL_T, RED_TAG)              # red steel toolbox

# Tall steel tripod sodium work lamp beside east side of inspection bench
TL_X, TL_Y = 6.72, -1.05
for ang in (0, 120, 240):
    a = math.radians(ang)
    prod((TL_X + 0.34 * math.cos(a), TL_Y + 0.34 * math.sin(a), F), (TL_X, TL_Y, F + 0.52), 0.018, STEEL_T, YELLOW, sides=5)
prod((TL_X, TL_Y, F + 0.48), (TL_X, TL_Y, F + 1.88), 0.022, STEEL_T, YELLOW, sides=6)
pbox((TL_X - 0.22, TL_Y - 0.09, F + 1.88), (TL_X + 0.22, TL_Y + 0.09, F + 2.08), STEEL_T, STEEL_DARK)
pbox((TL_X - 0.18, TL_Y - 0.10, F + 1.91), (TL_X + 0.18, TL_Y - 0.08, F + 2.05), PAINT_T, SODIUM, light=2.4)
pm.solid((TL_X - 0.30, TL_Y - 0.30, F), (TL_X + 0.30, TL_Y + 0.30, F + 2.10))

# --- Heavy Platform Floor Freight Weigh Scale (x = 2.80, y = -3.55) ---
SC_X, SC_Y = 2.80, -3.55
pbox((SC_X - 0.58, SC_Y - 0.58, F), (SC_X + 0.58, SC_Y + 0.58, F + 0.09), STEEL_T, (84, 88, 86), solid=True)
# Tall dial column & big circular scale face facing south/west toward entry lane!
pbox((SC_X - 0.10, SC_Y + 0.48, F + 0.09), (SC_X + 0.10, SC_Y + 0.62, F + 1.52), STEEL_T, OLIVE_DARK, solid=True)
prod((SC_X, SC_Y + 0.50, F + 1.62), (SC_X, SC_Y + 0.62, F + 1.62), 0.28, STEEL_T, OLIVE_DARK, sides=12)
pm.face([(SC_X - 0.24, SC_Y + 0.494, F + 1.38), (SC_X + 0.24, SC_Y + 0.494, F + 1.38),
         (SC_X + 0.24, SC_Y + 0.494, F + 1.86), (SC_X - 0.24, SC_Y + 0.494, F + 1.86)],
        (0, -1, 0), DIAL_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
pm.face([(SC_X + 0.24, SC_Y + 0.625, F + 1.38), (SC_X - 0.24, SC_Y + 0.625, F + 1.38),
         (SC_X - 0.24, SC_Y + 0.625, F + 1.86), (SC_X + 0.24, SC_Y + 0.625, F + 1.86)],
        (0, 1, 0), STEEL_T, OLIVE_DARK)
# Strapped wooden crate sitting on the scale platform waiting to be weighed!
pbox((SC_X - 0.38, SC_Y - 0.36, F + 0.09), (SC_X + 0.38, SC_Y + 0.28, F + 0.66), CRATE_T, (255, 255, 255),
     faces={'x': dict(texture=CRATE_T, fit=True), 'y': dict(texture=CRATE_T, fit=True)}, solid=True)

# --- Secondary low sorting table in east bay (clear of windows and aisles!) ---
ST_X, ST_Y = 8.65, -0.45
pbox((ST_X - 0.48, ST_Y - 1.05, F + 0.72), (ST_X + 0.48, ST_Y + 1.05, F + 0.77), PLANK_T, (214, 192, 158))
for lx in (ST_X - 0.42, ST_X + 0.42):
    for ly in (ST_Y - 0.96, ST_Y + 0.96):
        pbox((lx - 0.04, ly - 0.04, F), (lx + 0.04, ly + 0.04, F + 0.72), STEEL_T, OLIVE_DARK)
pm.solid((ST_X - 0.48, ST_Y - 1.05, F), (ST_X + 0.48, ST_Y + 1.05, F + 0.77))
pbox((ST_X - 0.32, ST_Y - 0.80, F + 0.77), (ST_X + 0.32, ST_Y - 0.14, F + 1.16), CRATE_T, (255, 255, 255),
     faces={'x': dict(texture=CRATE_T, fit=True), 'y': dict(texture=CRATE_T, fit=True)})
pm.solid((ST_X - 0.32, ST_Y - 0.80, F + 0.77), (ST_X + 0.32, ST_Y - 0.14, F + 1.16))
# Ship's brass wheel / seized nautical curio lying on sorting table
for k in range(8):
    a = k * math.pi / 4
    prod((ST_X, ST_Y + 0.46, F + 0.81), (ST_X + 0.36 * math.cos(a), ST_Y + 0.46 + 0.36 * math.sin(a), F + 0.81),
         0.016, PLANK_T, (116, 76, 44), sides=6)
prod((ST_X, ST_Y + 0.46, F + 0.77), (ST_X, ST_Y + 0.46, F + 0.85), 0.07, STEEL_T, BRASS, sides=8)

# --- Numbered Seized Curiosities Shelving Racks (clear of EVERY arched window!) ---
def rack(x0, y0, x1, y1, facing, header_tex, items_fn, tiers=(0.14, 0.72, 1.30, 1.88)):
    """Heavy bolted olive-grey steel warehouse rack."""
    # Back / side corner uprights
    top = F + 2.42
    for lx in (x0 + 0.03, x1 - 0.03):
        for ly in (y0 + 0.03, y1 - 0.03):
            pbox((lx - 0.025, ly - 0.025, F), (lx + 0.025, ly + 0.025, top), STEEL_T, OLIVE_DARK)
    for tz in tiers:
        pbox((x0, y0, F + tz), (x1, y1, F + tz + 0.038), STEEL_T, STEEL_MID)
    # Header number strip across the top front!
    if facing == '+x':
        pm.face([(x1 + 0.008, y0, top - 0.32), (x1 + 0.008, y1, top - 0.32),
                 (x1 + 0.008, y1, top), (x1 + 0.008, y0, top)],
                (1, 0, 0), header_tex, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
    elif facing == '-x':
        pm.face([(x0 - 0.008, y1, top - 0.32), (x0 - 0.008, y0, top - 0.32),
                 (x0 - 0.008, y0, top), (x0 - 0.008, y1, top)],
                (-1, 0, 0), header_tex, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
    pm.solid((x0, y0, F), (x1, y1, top))
    items_fn(x0, y0, x1, y1, [F + tz + 0.038 for tz in tiers])


def items_a(x0, y0, x1, y1, zs):
    cx = (x0 + x1) / 2
    # Bottom: sealed crates & coiled rope
    pbox((cx - 0.24, y0 + 0.22, zs[0]), (cx + 0.24, y0 + 0.92, zs[0] + 0.44), PLANK_T, (186, 152, 108),
         faces={'x': dict(texture=CRATE_T, fit=True)})
    prod((cx, y0 + 1.55, zs[0]), (cx, y0 + 1.55, zs[0] + 0.24), 0.26, PAINT_T, (186, 162, 118), sides=10)
    prod((cx, y0 + 1.55, zs[0] + 0.22), (cx, y0 + 1.55, zs[0] + 0.25), 0.14, PAINT_T, (124, 104, 72), sides=10)
    pbox((cx - 0.24, y1 - 1.10, zs[0]), (cx + 0.24, y1 - 0.24, zs[0] + 0.42), PLANK_T, (152, 108, 72))
    # Iron corner bands on wooden chest
    for by in (y1 - 1.02, y1 - 0.34):
        pbox((cx - 0.25, by - 0.02, zs[0]), (cx + 0.25, by + 0.02, zs[0] + 0.43), STEEL_T, STEEL_DARK)
    # Tier 2: terracotta urns, locked brass case, vintage suitcase with straps & handle
    for vy, vr, vh in ((y0 + 0.45, 0.12, 0.38), (y0 + 0.85, 0.10, 0.30)):
        prod((cx, vy, zs[1]), (cx, vy, zs[1] + vh * 0.65), vr, PAINT_T, (184, 108, 74), sides=9, end_radius=vr * 1.15)
        prod((cx, vy, zs[1] + vh * 0.65), (cx, vy, zs[1] + vh), vr * 0.55, PAINT_T, (172, 96, 66), sides=8)
    pbox((cx - 0.20, y0 + 1.30, zs[1]), (cx + 0.20, y0 + 1.98, zs[1] + 0.28), STEEL_T, (58, 72, 68))
    pbox((cx + 0.19, y0 + 1.58, zs[1] + 0.16), (cx + 0.22, y0 + 1.70, zs[1] + 0.22), STEEL_T, BRASS)  # brass clasp
    pbox((cx + 0.19, y0 + 1.38, zs[1] + 0.06), (cx + 0.22, y0 + 1.48, zs[1] + 0.18), PAINT_T, RED_TAG)
    pbox((cx - 0.18, y1 - 0.95, zs[1]), (cx + 0.18, y1 - 0.28, zs[1] + 0.36), PAINT_T, (124, 72, 52))
    for sy in (y1 - 0.82, y1 - 0.41):
        pbox((cx - 0.19, sy - 0.02, zs[1]), (cx + 0.19, sy + 0.02, zs[1] + 0.37), PAINT_T, (72, 44, 32))
    pbox((cx + 0.18, y1 - 0.66, zs[1] + 0.36), (cx + 0.20, y1 - 0.56, zs[1] + 0.40), STEEL_T, BRASS)
    # Tier 3: seized crate, steel evidence box + THE ONE SMALL JOKE: tagged pink yard flamingo held for NO PERMIT!
    pbox((cx - 0.22, y0 + 0.26, zs[2]), (cx + 0.22, y0 + 0.92, zs[2] + 0.34), PLANK_T, (182, 148, 104))
    pbox((cx - 0.12, y0 + 1.25, zs[2]), (cx + 0.12, y0 + 1.85, zs[2] + 0.40), STEEL_T, (64, 62, 58))
    pbox((cx + 0.12, y0 + 1.48, zs[2] + 0.14), (cx + 0.14, y0 + 1.62, zs[2] + 0.24), PAINT_T, RED_TAG)
    # Pink lawn flamingo (Bay 03!) standing dead serious on thin steel legs with a red NO PERMIT tag
    fy = y1 - 0.62
    prod((cx - 0.02, fy - 0.02, zs[2]), (cx - 0.02, fy - 0.02, zs[2] + 0.22), 0.008, STEEL_T, (176, 180, 182), sides=4)
    prod((cx + 0.02, fy + 0.02, zs[2]), (cx + 0.02, fy + 0.02, zs[2] + 0.22), 0.008, STEEL_T, (176, 180, 182), sides=4)
    pbox((cx - 0.08, fy - 0.12, zs[2] + 0.20), (cx + 0.08, fy + 0.12, zs[2] + 0.32), PAINT_T, (236, 108, 148))
    prod((cx + 0.01, fy + 0.08, zs[2] + 0.28), (cx + 0.02, fy + 0.14, zs[2] + 0.44), 0.024, PAINT_T, (236, 108, 148), sides=6)
    pbox((cx - 0.02, fy + 0.12, zs[2] + 0.42), (cx + 0.06, fy + 0.20, zs[2] + 0.47), PAINT_T, (236, 108, 148))
    pbox((cx + 0.06, fy + 0.14, zs[2] + 0.42), (cx + 0.11, fy + 0.18, zs[2] + 0.45), PAINT_T, (42, 38, 36))
    pbox((cx + 0.10, fy - 0.06, zs[2] + 0.22), (cx + 0.12, fy + 0.04, zs[2] + 0.31), PAINT_T, RED_TAG)


def items_b(x0, y0, x1, y1, zs):
    cx = (x0 + x1) / 2
    for idx, y in enumerate((y0 + 0.55, y0 + 1.45, y0 + 2.40, y1 - 0.55)):
        if idx % 2 == 0:
            pbox((cx - 0.24, y - 0.32, zs[0]), (cx + 0.24, y + 0.32, zs[0] + 0.42), PLANK_T, (186, 152, 108),
                 faces={'x': dict(texture=CRATE_T, fit=True)})
        else:
            pbox((cx - 0.24, y - 0.32, zs[0]), (cx + 0.24, y + 0.32, zs[0] + 0.42), PLANK_T, (168, 134, 92))
    # Ship's brass lantern, spice boxes, antique globe, rolled rugs
    prod((cx, y0 + 0.52, zs[1]), (cx, y0 + 0.52, zs[1] + 0.36), 0.12, STEEL_T, BRASS, sides=8)
    pbox((cx - 0.20, y0 + 1.15, zs[1]), (cx + 0.20, y0 + 1.85, zs[1] + 0.30), PAINT_T, (152, 68, 52))
    for sy in (y0 + 1.28, y0 + 1.72):
        pbox((cx - 0.21, sy - 0.02, zs[1]), (cx + 0.21, sy + 0.02, zs[1] + 0.31), PLANK_T, (108, 72, 44))
    prod((cx, y1 - 0.85, zs[1] + 0.16), (cx, y1 - 0.85, zs[1] + 0.34), 0.15, PAINT_T, (84, 132, 152), sides=10)
    prod((cx, y1 - 0.85, zs[1]), (cx, y1 - 0.85, zs[1] + 0.16), 0.04, STEEL_T, BRASS, sides=6)
    for ry, col in ((y0 + 0.65, (148, 56, 48)), (y0 + 1.45, (68, 92, 118)), (y0 + 2.35, (138, 120, 62))):
        prod((cx - 0.20, ry, zs[2] + 0.09), (cx + 0.20, ry, zs[2] + 0.09), 0.09, PAINT_T, col, sides=8)
    pbox((cx - 0.22, y1 - 0.90, zs[2]), (cx + 0.22, y1 - 0.24, zs[2] + 0.32), PLANK_T, (186, 152, 108))


def items_c(x0, y0, x1, y1, zs):
    cx = (x0 + x1) / 2
    for idx, y in enumerate((y0 + 0.52, y0 + 1.55, y1 - 0.58)):
        pbox((cx - 0.24, y - 0.36, zs[0]), (cx + 0.24, y + 0.36, zs[0] + 0.44), PLANK_T, (186, 152, 108),
             faces={'x': dict(texture=CRATE_T, fit=True)})
    # Glass fishing floats & wooden chests
    for fy, col in ((y0 + 0.45, (108, 168, 152)), (y0 + 0.82, (124, 152, 174)), (y0 + 1.18, (182, 154, 92))):
        prod((cx, fy, zs[1]), (cx, fy, zs[1] + 0.24), 0.12, PAINT_T, col, sides=9, end_radius=0.08)
    pbox((cx - 0.20, y1 - 1.05, zs[1]), (cx + 0.20, y1 - 0.25, zs[1] + 0.34), PLANK_T, (118, 82, 50))
    # Brass diving helmet & seized cartons on tier 3
    prod((cx, y0 + 0.65, zs[2]), (cx, y0 + 0.65, zs[2] + 0.36), 0.17, STEEL_T, BRASS, sides=10, end_radius=0.12)
    pbox((cx - 0.20, y0 + 1.25, zs[2]), (cx + 0.20, y0 + 1.98, zs[2] + 0.30), PLANK_T, (176, 146, 104))
    pbox((cx - 0.18, y1 - 0.90, zs[2]), (cx + 0.18, y1 - 0.25, zs[2] + 0.28), PAINT_T, (132, 62, 50))


rack(XW + 0.04, -3.55, XW + 0.72, 0.05, '+x', 'cs_lots_a', items_a)
rack(XW + 0.04, 0.45, XW + 0.72, 4.05, '+x', 'cs_lots_b', items_b)
rack(XE - 0.72, -1.40, XE - 0.04, 2.05, '-x', 'cs_lots_c', items_c)

# North wall steel locker cabinet cleanly between north arched windows (x = 6.45 .. 7.95)
pbox((6.45, YN - 0.56, F), (7.95, YN - 0.04, F + 1.92), STEEL_T, OLIVE_MID, solid=True)
for lx in (6.48, 6.98, 7.48):
    pbox((lx, YN - 0.58, F + 0.06), (lx + 0.46, YN - 0.56, F + 1.86), STEEL_T, OLIVE_DARK)
    pbox((lx + 0.36, YN - 0.60, F + 0.95), (lx + 0.40, YN - 0.58, F + 1.12), STEEL_T, STEEL_LT)

# --- South-east cargo staging pallet, steel drums & hand truck (kept LOW so south arched windows stay open!) ---
PAL_X, PAL_Y = 8.40, -6.40
pbox((PAL_X - 0.85, PAL_Y - 0.62, F), (PAL_X + 0.85, PAL_Y + 0.62, F + 0.12), PLANK_T, (164, 130, 88), solid=True)
pbox((PAL_X - 0.76, PAL_Y - 0.50, F + 0.12), (PAL_X - 0.04, PAL_Y + 0.42, F + 0.78), CRATE_T, (255, 255, 255),
     faces={'x': dict(texture=CRATE_T, fit=True), 'y': dict(texture=CRATE_T, fit=True)}, solid=True)
pbox((PAL_X + 0.06, PAL_Y - 0.44, F + 0.12), (PAL_X + 0.74, PAL_Y + 0.34, F + 0.64), PLANK_T, (186, 154, 108), solid=True)
# Two non-exploding painted steel cargo drums (blue & olive)
for dx, dy, col in ((10.45, -6.60, (66, 98, 128)), (10.75, -5.85, OLIVE_MID)):
    prod((dx, dy, F), (dx, dy, F + 0.88), 0.28, STEEL_T, col, sides=12)
    prod((dx, dy, F + 0.88), (dx, dy, F + 0.91), 0.29, STEEL_T, STEEL_DARK, sides=12)
    pm.solid((dx - 0.28, dy - 0.28, F), (dx + 0.28, dy + 0.28, F + 0.91))
# Yellow steel hand truck (dolly) parked beside pallet
HT_X, HT_Y = 9.72, -6.10
pbox((HT_X - 0.20, HT_Y - 0.04, F), (HT_X + 0.20, HT_Y + 0.24, F + 0.03), STEEL_T, YELLOW)
prod((HT_X - 0.16, HT_Y, F + 0.03), (HT_X - 0.16, HT_Y - 0.08, F + 1.18), 0.018, STEEL_T, YELLOW, sides=6)
prod((HT_X + 0.16, HT_Y, F + 0.03), (HT_X + 0.16, HT_Y - 0.08, F + 1.18), 0.018, STEEL_T, YELLOW, sides=6)
prod((HT_X - 0.18, HT_Y - 0.08, F + 1.18), (HT_X + 0.18, HT_Y - 0.08, F + 1.18), 0.020, STEEL_T, STEEL_DARK, sides=6)
prod((HT_X - 0.22, HT_Y - 0.08, F + 0.12), (HT_X - 0.17, HT_Y - 0.08, F + 0.12), 0.12, PAINT_T, (34, 34, 34), sides=9)
prod((HT_X + 0.17, HT_Y - 0.08, F + 0.12), (HT_X + 0.22, HT_Y - 0.08, F + 0.12), 0.12, PAINT_T, (34, 34, 34), sides=9)
pm.solid((HT_X - 0.22, HT_Y - 0.12, F), (HT_X + 0.22, HT_Y + 0.26, F + 1.20))

# Red fire extinguisher mounted on west wall near south corner
FX_Y = -5.85
prod((XW + 0.16, FX_Y, F + 0.90), (XW + 0.16, FX_Y, F + 1.38), 0.085, STEEL_T, RED_TAG, sides=9)
prod((XW + 0.16, FX_Y, F + 1.38), (XW + 0.16, FX_Y, F + 1.46), 0.03, STEEL_T, STEEL_DARK, sides=6)

pm.make()
gm.make(glass=True)

# ---------------------------------------------------------------------------------------------------- people (4 total, active [Shop.]!)
# Clerk (model 71 = wmysgrd, grey/navy guard uniform!) inside glass box office at the pass-through window
CLERK = (0.52, 5.42)
PAY = (0.52, 4.02)
NODES = [
    (DOOR_S_C, OUT_S - 1.50),       # 1 outside south street door
    (DOOR_S_C, YS + 1.05),          # 2 inside south door
    (0.52, -4.60),                  # 3 main lane at STOP/scale
    (0.52, -0.80),                  # 4 main lane beside inspection bench
    (0.52, 3.30),                   # 5 junction south of office
    (0.52, 4.02),                   # 6 service pass-through window (Pay)
    (3.95, 3.45),                   # 7 east along yellow lane
    (8.60, 4.00),                   # 8 wharf approach
    (OUT_E + 1.40, DOOR_E_C),       # 9 outside east wharf door
    (3.35, -1.85),                  # 10 wait spot near inspection bench
    (9.95, DOOR_E_C),               # 11 inside east wharf door
]
LINKS = '1-2,2-3,3-4,4-5,5-6,5-7,7-8,8-11,11-9,4-10,10-7'
EXITS = [(-17.8, OUT_S - 1.50), (-17.8, OUT_S - 4.20)]
SPOTS = [(10, 270), (7, 180), (4, 270)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(XW, YS, F - 0.35), *local(XE, YN, CEIL + 0.25))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.CustomsShedSF]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.CustomsShedSF]
Center=%s
Radius=45
PickRadius=30
Max=1
Interval=22,48
Clerk=71, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=6, %.0f
''' % (box, ANGLE % 360, node(4.60, 0.20), *local(*CLERK, F + 1.0), turn(180), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(0))

# Officer and truck driver arguing over papers across the opened crate on the long inspection bench!
CROWD = [
    (71, (4.02, -0.95), 270, 'COP_AMBIENT, Coplook_loop'),    # customs inspector facing east toward bench & driver
    (133, (6.82, -0.25), 90, 'ped, IDLE_chat'),               # truck driver gesturing/arguing facing west toward inspector
]
p.ini += '\n[Crowd.CustomsShedSF]\nRadius=45\nCenter=%s\n' % node(4.60, 0.20) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(DOOR_S_C, OUT_S - 3.2, F + 0.5)
p.opening((DS_H0 + 0.03, -8.625, F), (DS_H1 - 0.03, YS, DOOR_H), axis=1)
p.opening((XE, DE_H0 + 0.03, F), (11.680, DE_H1 - 0.03, DOOR_H), axis=0)
p.explain('the opening at -0.8 ends 39.8 cm from the outer wall',
          'gen_whouse01_sfse has a 40 cm recessed brick door alcove; the steel doors sit at the original green door face (-8.625)')
p.explain('the opening at 5.7 ends 39.8 cm from the outer wall',
          'gen_whouse01_sfse has a 40 cm recessed brick door alcove; the steel doors sit at the original green door face (11.680)')
for wall, s0, s1 in WINDOWS:
    if wall == 'S':
        p.opening((s0, OUT_S, SILL), (s1, YS, ARCH_TOP), axis=1)
    elif wall == 'E':
        p.opening((XE, s0, SILL), (OUT_E, s1, ARCH_TOP), axis=0)
    elif wall == 'N':
        p.opening((s0, YN, SILL), (s1, OUT_N, ARCH_TOP), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'south door inside': (DOOR_S_C, YS + 1.15),
    'east door inside': (XE - 1.15, DOOR_E_C),
    'east wharf outside': (OUT_E + 2.20, DOOR_E_C),
    'office pass-through': PAY,
    'inside office': (0.55, 7.65),
    'office door inside': (2.70, 5.55),
    'inspection bench west': (3.75, -1.65),
    'inspection bench east': (7.25, -0.45),
    'weigh scale': (2.80, -4.95),
    'seized shelves west': (-0.30, 0.20),
    'seized shelves east': (10.10, 0.30),
    'dog basket': (4.95, 5.55),
    'sorting table': (9.80, -0.45),
    'cargo pallet': (7.20, -6.20),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_S_C, YS + 1.2, F + 1.65), (XE - 1.2, DOOR_E_C, F + 1.65), (0.6, -4.0, F + 1.65),
    (0.6, 2.8, F + 1.65), (3.5, 3.3, F + 1.65), (7.6, 3.8, F + 1.65),
    (7.3, -2.5, F + 1.65), (10.0, 0.5, F + 1.65), (0.5, 7.5, F + 1.65),
    (2.5, 5.8, F + 1.65), (3.6, -6.2, F + 1.65), (5.5, 6.2, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((0.15, -24.5, -0.2), (0.15, -8.5, -0.9), (1280, 800), 60)
    front.save(os.path.join(folder, 'front.png'))
    above = look((4.90, 0.25, 22.0), (4.90, 0.28, -2.5), (1280, 800), 56, cut=B.position[2] + 1.95)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((0.25, -7.25, F + 1.72), (4.20, 2.60, F + 1.25), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((9.95, 6.10, F + 1.85), (1.85, -1.80, F + 1.05), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    east = look((21.5, 5.2, -0.3), (11.5, 5.8, -0.9), (1280, 800), 62)
    east.save(os.path.join(folder, 'east_front.png'))
    office = look((3.10, 8.60, F + 1.68), (-0.45, 5.80, F + 1.02), (1280, 800), 80)
    office.save(os.path.join(folder, 'office.png'))
    shelves = look((2.15, -1.20, F + 1.55), (-1.45, -0.45, F + 1.25), (1280, 800), 74)
    shelves.save(os.path.join(folder, 'shelves.png'))
    bench = look((3.55, -4.85, F + 1.65), (5.65, -0.35, F + 1.05), (1280, 800), 76)
    bench.save(os.path.join(folder, 'bench.png'))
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
