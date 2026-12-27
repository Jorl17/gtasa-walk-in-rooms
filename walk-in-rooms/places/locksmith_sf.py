"""Iron & Key Locksmith and Safe Co. in San Fierro: the south brick wing of burgalrystore_sfs.

A tall, narrow 1992 locksmith and safe shop entered through the existing green double-door arch in the south brick alley
(keeping the north Harry Plums loading bay and burglary mission van completely untouched). Inside: oiled worn timber
floorboards, dark bottle-green painted vertical boards under smoked plaster walls, a towering pegboard wall packed with
hooks and thousands of brass and steel keys with an iron rolling ladder, rows of weathered dark-green iron safes of
different eras (including one slightly ajar), a heavy key-cutting workbench with dual-vise duplicator and grinder behind
a riveted steel wire security screen with a brass pass-through bell, a framed padlock and deadbolt display, a steel hand
truck, and long-drop caged amber bulbs hanging from dark timber ceiling beams.

The existing arched street window (Window 1) and the arched transom above the green door are cut open and fitted with
real iron mullions and clear glass.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import scene
import sets
import txd
from place import Place

p = Place('LocksmithSF', 'burgalrystore_sfs', (-2111, -27), 102080, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of burgalrystore_sfs: local +x = world -y (South), local +y = world +x (East/street), local +z = Up.
# Outer ground / sidewalk slab around the south wing is dead flat at local z = -2.656.
GROUND = -2.656
F = -2.60                          # 5.6 cm above the -2.656 slab (clears >= 4 cm rule everywhere)
H = 1.68                           # 4.28 m tall narrow workshop, well below peeling ceiling at 2.406

X0, X1 = 10.90, 15.60              # 4.70 m wide (clear of skylight ending at 10.46 and Window 2 ending at 8.586)
Y0, Y1 = -1.90, 7.60               # 9.50 m long (west back wall to east street wall)

# Existing painted green door opening on +x (south alley) wall:
DOOR_RAW_Y = (-1.008, 0.617)
DOOR_RAW_TOP = -0.211
DOOR_CY = (DOOR_RAW_Y[0] + DOOR_RAW_Y[1]) / 2.0        # -0.1955
DOOR_W, DOOR_H = 0.95, 2.10                             # real door size ('glass' wood with wire glass)
DOOR_Y0, DOOR_Y1 = DOOR_CY - DOOR_W / 2, DOOR_CY + DOOR_W / 2
DOOR_TOP = F + DOOR_H                                   # -0.50
# Clear wall opening 3 cm narrower on left, right & top so the swinging leaf overlaps its frame >= 2.5 cm!
DOOR_CLR_Y0, DOOR_CLR_Y1 = DOOR_Y0 + 0.035, DOOR_Y1 - 0.035
DOOR_CLR_TOP = DOOR_TOP - 0.035

# Arched transom window above the green door (ws_warehswin1)
TRANS_Y = (-1.148, 0.750)
TRANS_Z0, TRANS_Z1 = -0.070, 0.695

# Existing tall arched warehouse window (Window 1) on +y (east street) wall
WIN_X = (13.156, 15.055)
WIN_SILL, WIN_SPRING, WIN_ARCH = -1.836, 0.453, 1.219
WIN_CX = (WIN_X[0] + WIN_X[1]) / 2.0
WIN_RX = (WIN_X[1] - WIN_X[0]) / 2.0
WIN_RZ = WIN_ARCH - WIN_SPRING
WIN_GLASS_Y = 8.094

OUT_X = 16.172
OUT_Y = 8.352

# ---------------------------------------------------------------------------------------------------- colours & fonts
STEEL = sets.STEEL
WOOD = sets.WOOD
DARK = sets.DARK

IRON = (38, 42, 46)
IRON_MID = (64, 68, 72)
BRASS = (196, 158, 72)
BRASS_DK = (138, 108, 44)
COPPER = (164, 106, 66)
SAFE_GRN = (52, 76, 58)
SAFE_OLV = (68, 84, 58)
SAFE_SLT = (54, 72, 70)
SAFE_DK = (34, 48, 38)
CREAM = (232, 222, 198)
PAPER = (218, 206, 178)
INK = (28, 26, 24)
RUST = (136, 58, 38)
BOARD_COL = (40, 56, 46)           # dark bottle-green painted boards
OAK = (118, 82, 50)
OAK_DK = (76, 52, 32)
AMBER = (255, 214, 128)


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def worn(img, seed=1, amt=1.0):
    rng = np.random.default_rng(seed)
    a = np.asarray(img.convert('RGB'), float)
    h, w = a.shape[:2]
    stains = np.asarray(Image.fromarray(rng.integers(0, 255, (10, 10), np.uint8)).resize((w, h), Image.BICUBIC), float)
    a += (stains[..., None] - 128) * 0.09 * amt + rng.normal(0, 3.8 * amt, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def make_sign(name, size, bg, lines, border=None, face='georgiab', seed=1):
    w, h = size
    img = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 28))
        d.rectangle((11, 11, w - 12, h - 12), outline=border, width=1)
    for y, text, tall, colour in lines:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, worn(img, seed, 0.55))


# ---------------------------------------------------------------------------------------------------- textures
# 1. Oiled dark worn workshop floorboards (subtle oil darkening, weathered seams)
rng = np.random.RandomState(201)
fl = np.zeros((256, 256, 3), float)
fl[:, :] = (88, 66, 46)
for py in range(0, 256, 32):
    tone = rng.uniform(-14, 12)
    fl[py:py + 32, :] += (tone, tone * 0.85, tone * 0.7)
    fl[py:py + 2, :] -= 38
    for _ in range(18):
        sy = py + rng.randint(2, 30)
        fl[sy:sy + 1, :] += rng.uniform(-8, 6)
    jx = rng.randint(16, 240)
    fl[py:py + 32, jx:jx + 2] -= 32
fl += rng.normal(0, 4.5, (256, 256, 1))
FLOOR_T = p.texture('ls_floor', Image.fromarray(np.clip(fl, 0, 255).astype(np.uint8)), plain=True)

# 2. Dark bottle-green painted vertical tongue-and-groove boards
rng = np.random.RandomState(202)
bd = np.zeros((256, 256, 3), float)
bd[:, :] = (42, 60, 48)
for px in range(0, 256, 16):
    shade = rng.uniform(-9, 9)
    bd[:, px:px + 16] += (shade * 0.7, shade, shade * 0.8)
    bd[:, px:px + 2] -= 26
    bd[:, px + 2:px + 3] += 8
bd += rng.normal(0, 3.2, (256, 256, 1))
BOARD_T = p.texture('ls_boards', Image.fromarray(np.clip(bd, 0, 255).astype(np.uint8)), plain=True)

# 3. Seamless smoked aged grey-cream upper plaster (slightly dingy, 1992 workshop feel — zero tile grid seams!)
rng = np.random.RandomState(203)
up = np.full((256, 256, 3), (178, 170, 152), float)
yy, xx = np.mgrid[0:256, 0:256] * (2 * math.pi / 256)
pat = (np.sin(xx * 2 + 0.4) * np.cos(yy * 2 - 0.3) * 5.0
       + np.sin(xx * 3 - yy * 2 + 1.1) * 3.5
       + np.cos(xx * 5 + yy * 3 + 2.0) * 2.5)
up += pat[..., None] + rng.normal(0, 3.2, (256, 256, 1))
UPPER_T = p.texture('ls_upper', Image.fromarray(np.clip(up, 0, 255).astype(np.uint8)), plain=True)

# Match surrounding building brick texture for the arched exterior spandrels
BRICK_T = p.texture('ls_brick', Image.fromarray(txd.image(B.archive, 'ws_altz_wall1')[..., :3].astype(np.uint8)), plain=True)

# 4. Dark soot-stained ceiling planks
rng = np.random.RandomState(204)
cl = np.full((128, 128, 3), (52, 46, 40), float)
for py in range(0, 128, 16):
    cl[py:py + 16, :] += rng.uniform(-6, 6)
    cl[py:py + 1, :] -= 20
cl += rng.normal(0, 3.5, (128, 128, 1))
CEIL_T = p.texture('ls_ceil', Image.fromarray(np.clip(cl, 0, 255).astype(np.uint8)), plain=True)

# 5. Hammered dark green safe enamel
rng = np.random.RandomState(205)
sf = np.full((128, 128, 3), (62, 86, 66), float)
mottle = np.asarray(Image.fromarray(rng.randint(0, 255, (16, 16)).astype(np.uint8)).resize((128, 128), Image.BICUBIC), float)
sf += (mottle[..., None] - 128) * 0.12 + rng.normal(0, 5.0, (128, 128, 1))
SAFE_T = p.texture('ls_safe', Image.fromarray(np.clip(sf, 0, 255).astype(np.uint8)), plain=True)

# 6. Ribbed oil-resistant rubber doormat
mat = Image.new('RGB', (64, 64), (42, 42, 40))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(24, 24, 22))
MAT_T = p.texture('ls_mat', mat, plain=True)

# 7. Crisp pegboard packed with THOUSANDS of hooks & hanging brass/steel/nickel keys (512 x 512)
rng = np.random.RandomState(206)
kb = Image.new('RGB', (512, 512), (32, 34, 30))
dk = ImageDraw.Draw(kb)
# pegboard holes
for y in range(8, 512, 16):
    for x in range(8, 512, 16):
        dk.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(16, 18, 16))
# Horizontal section rails and white label strips
key_cols = [
    (202, 166, 78), (218, 186, 94), (176, 142, 62),    # brass
    (176, 180, 184), (146, 152, 158), (196, 198, 200), # nickel / steel
    (168, 118, 72),                                     # bronze
]
tags = ['HOUSE', 'PADLOCK', 'AUTO', 'CABINET', 'MAILBOX', 'OFFICE', 'MASTER', 'SAFE']
for row in range(8):
    ry = row * 64
    dk.rectangle((0, ry, 511, ry + 11), fill=(66, 50, 36))
    dk.line((0, ry + 11, 511, ry + 11), fill=(20, 18, 14), width=1)
    # occasional white paper category tag
    dk.rectangle((10, ry + 1, 78, ry + 10), fill=(224, 214, 184))
    dk.text((44, ry + 5), tags[row], font=font(8, 'arialbd'), fill=(28, 26, 22), anchor='mm')
    dk.rectangle((260, ry + 1, 326, ry + 10), fill=(224, 214, 184))
    dk.text((293, ry + 5), 'NO. %d00' % (row + 1), font=font(8, 'arialbd'), fill=(28, 26, 22), anchor='mm')
    # 20 hooks per row with clustered keys of varying lengths
    for col in range(20):
        hx = 14 + col * 25
        # brass/steel hook pin
        dk.rectangle((hx - 2, ry + 14, hx + 2, ry + 19), fill=(116, 118, 114))
        kc = key_cols[(row * 7 + col * 3 + rng.randint(0, 3)) % len(key_cols)]
        count = rng.randint(2, 5)
        for j in range(count):
            ox = rng.randint(-3, 4)
            oy = j * 2
            klen = rng.randint(22, 34)
            c2 = tuple(max(30, min(255, c + rng.randint(-20, 18))) for c in kc)
            # key bow (head)
            dk.ellipse((hx + ox - 5, ry + 17 + oy, hx + ox + 5, ry + 27 + oy), fill=c2, outline=(26, 24, 18))
            dk.ellipse((hx + ox - 1, ry + 19 + oy, hx + ox + 1, ry + 22 + oy), fill=(28, 30, 26))
            # key blade + teeth
            dk.rectangle((hx + ox - 2, ry + 26 + oy, hx + ox + 2, ry + 26 + oy + klen // 2), fill=c2)
            for ty in range(ry + 30 + oy, ry + 24 + oy + klen // 2, 3):
                dk.line((hx + ox + 2, ty, hx + ox + 4, ty), fill=c2, width=1)
KEYS_T = p.texture('ls_keys', worn(kb, 207, 0.35))

# 8. Padlock & deadbolt display board texture (512 x 256)
pb = Image.new('RGB', (512, 256), (48, 38, 30))
dp = ImageDraw.Draw(pb)
dp.rectangle((6, 6, 505, 249), outline=BRASS_DK, width=4)
dp.rectangle((14, 14, 497, 38), fill=BOARD_COL)
dp.text((256, 26), 'PADLOCKS  ·  DEADBOLTS  ·  CYLINDERS', font=font(15, 'arialbd'), fill=CREAM, anchor='mm')
for r in range(3):
    for c in range(7):
        px, py = 46 + c * 68, 76 + r * 62
        dp.rectangle((px - 22, py - 24, px + 22, py + 24), fill=(36, 32, 28), outline=(72, 62, 52))
        if (r + c) % 3 == 0:
            # brass padlock
            dp.arc((px - 9, py - 20, px + 9, py - 2), 180, 0, fill=(176, 180, 184), width=3)
            dp.rectangle((px - 11, py - 9, px + 11, py + 12), fill=BRASS, outline=(96, 74, 28), width=2)
            dp.ellipse((px - 2, py - 2, px + 2, py + 3), fill=(26, 24, 20))
        elif (r + c) % 3 == 1:
            # steel round deadbolt cylinder
            dp.ellipse((px - 13, py - 13, px + 13, py + 13), fill=(168, 172, 174), outline=(56, 58, 60), width=2)
            dp.ellipse((px - 7, py - 7, px + 7, py + 7), fill=(128, 132, 136))
            dp.line((px, py - 4, px, py + 4), fill=(24, 24, 24), width=2)
        else:
            # brass mortise lock plate
            dp.rectangle((px - 9, py - 18, px + 9, py + 18), fill=(182, 146, 68), outline=(92, 68, 28), width=2)
            dp.ellipse((px - 4, py - 10, px + 4, py - 2), fill=(32, 26, 18))
            dp.rectangle((px - 2, py + 2, px + 2, py + 10), fill=(32, 26, 18))
        dp.rectangle((px - 14, py + 15, px + 14, py + 22), fill=(224, 214, 184))
PADLOCK_T = p.texture('ls_padlocks', worn(pb, 208, 0.4))

# 9. Blueprint / lock mechanism diagram framed beside cutting bench
bp = Image.new('RGB', (256, 256), (30, 56, 86))
dbp = ImageDraw.Draw(bp)
for g in range(16, 256, 24):
    dbp.line((g, 0, g, 255), fill=(46, 78, 112), width=1)
    dbp.line((0, g, 255, g), fill=(46, 78, 112), width=1)
dbp.rectangle((10, 10, 245, 245), outline=(222, 232, 240), width=3)
dbp.text((128, 28), 'PIN TUMBLER CYLINDER', font=font(14, 'arialbd'), fill=(230, 238, 246), anchor='mm')
dbp.ellipse((46, 68, 146, 168), outline=(226, 234, 242), width=3)
dbp.ellipse((74, 96, 118, 140), outline=(226, 234, 242), width=2)
for i in range(5):
    px = 160 + i * 14
    dbp.rectangle((px, 68, px + 10, 108 + (i % 3) * 8), outline=(226, 234, 242), width=2)
    dbp.rectangle((px, 116 + (i % 3) * 8, px + 10, 152), outline=(242, 214, 134), width=2)
dbp.line((154, 114, 232, 114), fill=(242, 198, 92), width=2)
dbp.text((128, 224), 'SCALE 2:1  ·  SECTION A-A  ·  1978', font=font(11, 'arialbd'), fill=(208, 222, 236), anchor='mm')
BLUEPRINT_T = p.texture('ls_blueprint', worn(bp, 209, 0.4))

# 10. Crisp 1992 San Fierro wall calendar
cal = Image.new('RGB', (256, 256), (232, 224, 202))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 70), fill=(36, 56, 44))
dc.text((128, 26), 'IRON & KEY', font=font(24, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 52), 'OCTOBER 1992', font=font(16, 'arialbd'), fill=(224, 190, 102), anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 88), ch, font=font(14, 'arialbd'), fill=RUST if i == 0 else (36, 56, 44), anchor='mm')
dc.line((10, 100, 246, 100), fill=(154, 146, 130), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 4:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 118 + r * 22
        if day == 19:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=RUST, width=2)
        dc.text((x, y), str(day), font=font(13, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=IRON, width=4)
CAL_T = p.texture('ls_calendar', worn(cal, 210, 0.35))

# 11. Signs (dark green enamel, cream/gold lettering, one dry locksmith joke)
make_sign('ls_ext_sign', (512, 128), (34, 52, 40), [
    (0.36, 'IRON & KEY', .44, (236, 206, 124)),
    (0.74, 'LOCKSMITH  ·  SAFES', .20, CREAM),
], border=(208, 174, 88), face='georgiab', seed=211)

make_sign('ls_corner_sign', (512, 256), (34, 52, 40), [
    (0.28, 'LOCKSMITH', .28, (236, 206, 124)),
    (0.56, '& SAFES', .24, CREAM),
    (0.82, 'ENTRANCE IN ALLEY', .14, (216, 206, 176)),
], border=(208, 174, 88), face='georgiab', seed=212)

make_sign('ls_key_hdr', (512, 128), (26, 30, 28), [
    (0.50, 'KEYS CUT WHILE YOU WAIT', .46, (236, 206, 124)),
], border=BRASS, face='georgiab', seed=213)

make_sign('ls_bell_card', (256, 128), PAPER, [
    (0.36, 'PLEASE RING BELL', .24, INK),
    (0.70, 'FOR KEY SERVICE', .19, (38, 62, 44)),
], border=(38, 56, 44), face='arialbd', seed=214)

make_sign('ls_joke', (512, 256), (222, 210, 180), [
    (0.24, 'LOST YOUR COMBINATION?', .19, INK),
    (0.54, '$45 TO OPEN SAFE', .18, (36, 62, 44)),
    (0.80, '$65 IF YOU TRIED A CROWBAR', .16, RUST),
], border=OAK_DK, face='arialbd', seed=215)

make_sign('ls_hours', (256, 256), PAPER, [
    (0.18, 'IRON & KEY', .15, (36, 56, 44)),
    (0.39, 'Mon - Fri  8 - 6', .11, INK),
    (0.54, 'Saturday  9 - 4', .11, INK),
    (0.69, 'Sunday  Closed', .10, RUST),
    (0.85, 'Emergency Lockout', .09, (36, 56, 44)),
], border=(36, 56, 44), face='arialbd', seed=216)

make_sign('ls_safe_plate', (256, 64), (24, 30, 26), [
    (0.50, 'S.F. IRON WORKS · 1954', .34, (222, 192, 112)),
], border=BRASS_DK, face='georgiab', seed=217)

make_sign('ls_price_650', (128, 64), (232, 224, 192), [
    (0.32, 'USED SAFE', .22, INK),
    (0.70, '$650', .34, RUST),
], border=INK, face='arialbd', seed=218)

make_sign('ls_price_290', (128, 64), (232, 224, 192), [
    (0.32, 'FIREBOX', .22, INK),
    (0.70, '$290', .34, RUST),
], border=INK, face='arialbd', seed=219)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    # Tall narrow workshop: dark green painted boards up to F + 1.55 (-1.05), aged smoked plaster above to H (1.68)
    bands = (
        (F, F + 1.55, BOARD_T, 1.35, (238, 240, 236)),
        (F + 1.55, H, UPPER_T, 1.60, (224, 218, 206)),
    )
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
    # Skirting, dado rail & dark cornice
    for z0, z1, col, thick in (
        (F, F + 0.13, IRON, 0.025),
        (F + 1.53, F + 1.60, OAK_DK, 0.032),
        (H - 0.11, H, IRON, 0.030),
    ):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, BOARD_T, col)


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


# Floor, threshold slab to outer wall under green door, and dark timber ceiling with beams
flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 1.35)
# Doorway threshold stops 5 mm inside OUT_X so zero vertex protrudes past the building's bounding box
flat(X1, DOOR_RAW_Y[0] - 0.02, OUT_X - 0.005, DOOR_RAW_Y[1] + 0.02, F, True, FLOOR_T, 1.35)
# Step riser facing outside (+x) under threshold
m.face([(OUT_X - 0.005, DOOR_RAW_Y[0] - 0.02, GROUND - 0.01), (OUT_X - 0.005, DOOR_RAW_Y[1] + 0.02, GROUND - 0.01),
        (OUT_X - 0.005, DOOR_RAW_Y[1] + 0.02, F), (OUT_X - 0.005, DOOR_RAW_Y[0] - 0.02, F)], (1, 0, 0), STEEL, (86, 84, 80))
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 1.6, light=0.95)
m.solid((X0 - 0.05, Y0 - 0.05, F - 0.14), (OUT_X + 0.02, Y1 + 0.05, F))
m.solid((X0 - 0.05, Y0 - 0.05, H), (X1 + 0.05, Y1 + 0.05, H + 0.06))

# Four heavy dark timber ceiling beams running along x + black iron conduit pipe
for by in (-0.45, 2.00, 4.45, 6.45):
    m.box((X0, by - 0.11, H - 0.24), (X1, by + 0.11, H), BOARD_T, (46, 38, 30), skip='Z')
m.rod((X0 + 0.35, Y0, H - 0.14), (X0 + 0.35, Y1, H - 0.14), 0.026, STEEL, IRON, sides=6)
m.rod((X1 - 0.42, Y0, H - 0.14), (X1 - 0.42, Y1, H - 0.14), 0.026, STEEL, IRON, sides=6)

# Wall openings (clear opening overlaps swinging door leaf by 3.5 cm on left, right & top!)
south_holes = [
    (DOOR_CLR_Y0, DOOR_CLR_Y1, F, DOOR_CLR_TOP),
    (TRANS_Y[0], TRANS_Y[1], TRANS_Z0, TRANS_Z1),
]
east_holes = [
    (WIN_X[0], WIN_X[1], WIN_SILL, WIN_ARCH),
]
wall(0, X0, Y0, Y1, 1)
wall(0, X1, Y0, Y1, -1, south_holes)
wall(1, Y0, X0, X1, 1)
wall(1, Y1, X0, X1, -1, east_holes)
solid_wall(0, X0, Y0, Y1, -1)
solid_wall(0, X1, Y0, Y1, 1, south_holes)
solid_wall(1, Y0, X0, X1, -1)
solid_wall(1, Y1, X0, X1, 1, east_holes)
m.make()

# ---------------------------------------------------------------------------------------------------- windows & door
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)
fm = frames.mesh
gm = glass.mesh


def arch_window(axis, u0, u1, z_sill, z_spring, z_top, pane_at, inner_at, inner_sign):
    """Build a crisp dark-iron industrial arched window frame, mullions, interior oak sill, and clear glass."""
    uc = (u0 + u1) / 2.0
    ru = (u1 - u0) / 2.0
    rz = z_top - z_spring
    seg = 10

    def bx(a0, a1, z0, z1, deep=0.04, at=pane_at, col=IRON):
        low, high = [0, 0, z0], [0, 0, z1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = a0, a1
        fm.box(low, high, STEEL, col)

    pt = lambda u, z, d=pane_at: (d, u, z) if axis == 0 else (u, d, z)
    norm = (-1, 0, 0) if axis == 0 else (0, -1, 0)

    # Outer rectangular jambs & sill (inset 2.6 cm inside cut opening so ZERO coplanar overlap!)
    bx(u0 + 0.026, u0 + 0.082, z_sill + 0.026, z_spring)
    bx(u1 - 0.082, u1 - 0.026, z_sill + 0.026, z_spring)
    bx(u0 + 0.026, u1 - 0.026, z_sill + 0.026, z_sill + 0.082)
    bx(u0 + 0.026, u1 - 0.026, z_spring - 0.045, z_spring + 0.045)

    # Arch perimeter ring segments + subtle spandrel corner fill between arch curve and square cutout
    for i in range(seg):
        a0 = math.pi * i / seg
        a1 = math.pi * (i + 1) / seg
        p0 = (uc - ru * math.cos(a0), z_spring + rz * math.sin(a0))
        p1 = (uc - ru * math.cos(a1), z_spring + rz * math.sin(a1))
        fm.rod(pt(*p0), pt(*p1), 0.036, STEEL, IRON, sides=6)
        # dark painted spandrel triangle filling corner above arch so cut looks truly arched inside!
        cx = u0 if i < seg // 2 else u1
        corner = (cx, z_top)
        fm.face([pt(*p0, inner_at), pt(*p1, inner_at), pt(*corner, inner_at)], norm, UPPER_T, (218, 212, 200))
        # exterior brick spandrel uses ls_brick (never missing building texture!) and sits clear of building face
        fm.face([pt(*p0, pane_at + 0.025), pt(*corner, pane_at + 0.025), pt(*p1, pane_at + 0.025)], tuple(-v for v in norm), BRICK_T, (226, 218, 212))
    # Close the top-center seam between left/right spandrels on both inner and outer faces
    for side_at, nrm, tex_s, col_s in (
        (inner_at, norm, UPPER_T, (218, 212, 200)),
        (pane_at + 0.025, tuple(-v for v in norm), BRICK_T, (226, 218, 212)),
    ):
        fm.face([pt(u0, z_top, side_at), pt(u1, z_top, side_at), pt(uc, z_top, side_at - 0.001)], nrm, tex_s, col_s)
    # Seal bottom/side reveals inset 2.6 cm from cut.frame so ZERO coplanar faces AND ZERO wall slits!
    for edge_u, sgn in ((u0, 1), (u1, -1)):
        ua = edge_u + sgn * 0.026
        ub = edge_u + sgn * 0.078
        fm.box(pt(min(ua, ub), z_sill + 0.026, inner_at),
               pt(max(ua, ub), z_top - 0.026, pane_at + 0.04),
               BOARD_T, IRON)
    # Seal sill/bottom reveal for transom & Window 1 cleanly separated (>= 2.6 cm) from burgalrystore_sfs faces
    fm.box(pt(u0 + 0.026, z_sill - (0.052 if z_spring - z_sill <= 1.0 else -0.026), inner_at),
           pt(u1 - 0.026, z_sill + (0.03 if z_spring - z_sill <= 1.0 else 0.055), pane_at + 0.04),
           BOARD_T, SAFE_GRN if z_spring - z_sill <= 1.0 else IRON)
    # Extra flange strips on the inner wall face sealing any gap between inner wall() cut and reveal boxes
    if z_spring - z_sill > 1.0:
        for edge_u, sgn in ((u0, -1), (u1, 1)):
            fm.box(pt(edge_u - (0.055 if sgn < 0 else -0.026), z_sill - 0.05, inner_at - 0.03),
                   pt(edge_u + (0.055 if sgn > 0 else -0.026), z_top + 0.05, inner_at + 0.02),
                   BOARD_T, IRON)
        fm.box(pt(u0 - 0.055, z_top - 0.026, inner_at - 0.03),
               pt(u1 + 0.055, z_top + 0.05, inner_at + 0.02),
               BOARD_T, IRON)
    else:
        for edge_u, sgn in ((u0, -1), (u1, 1)):
            fm.box(pt(edge_u - (0.06 if sgn < 0 else -0.026), z_sill - 0.05, inner_at - 0.02),
                   pt(edge_u + (0.06 if sgn > 0 else -0.026), z_top + 0.05, inner_at + 0.03),
                   BOARD_T, IRON)
        fm.box(pt(u0 - 0.06, z_top - 0.026, inner_at - 0.02),
               pt(u1 + 0.06, z_top + 0.05, inner_at + 0.03),
               BOARD_T, IRON)
        # Close outer side of transom reveals tight without coplanar overlap on building header (-0.070)
        fm.box(pt(u0 + 0.026, z_sill - 0.052, inner_at + 0.02),
               pt(u1 - 0.026, z_sill + 0.015, pane_at + 0.05),
               BOARD_T, SAFE_GRN)

    # Inner mullions (rectangular lower grid + radial arch bars)
    if z_spring - z_sill > 1.0:
        for frac in (0.25, 0.50, 0.75):
            ux = u0 + (u1 - u0) * frac
            bx(ux - 0.018, ux + 0.018, z_sill + 0.05, z_spring - 0.03, deep=0.024)
        for frac in (0.33, 0.67):
            zz = z_sill + (z_spring - z_sill) * frac
            bx(u0 + 0.05, u1 - 0.05, zz - 0.018, zz + 0.018, deep=0.024)
        for a in (math.pi * 0.25, math.pi * 0.50, math.pi * 0.75):
            fm.rod(pt(uc, z_spring), pt(uc - ru * math.cos(a), z_spring + rz * math.sin(a)), 0.016, STEEL, IRON, sides=5)
    else:
        for frac in (0.25, 0.50, 0.75):
            ux = u0 + (u1 - u0) * frac
            zz = z_spring + rz * math.sqrt(max(0.0, 1.0 - ((ux - uc) / ru) ** 2))
            bx(ux - 0.016, ux + 0.016, z_sill + 0.04, zz, deep=0.022)

    # Clear glass polygon (rectangle + arch fan)
    arch_pts = [(uc - ru * math.cos(math.pi * i / seg), z_spring + rz * math.sin(math.pi * i / seg)) for i in range(seg + 1)]
    poly = [(u0, z_sill), (u1, z_sill)] + [(u, z) for u, z in reversed(arch_pts)]
    gm.face([pt(u, z) for u, z in poly], norm, 'a51_glass', (208, 222, 228), uv=[(0.02 + (u - u0) * 0.06, 0.02 + (z - z_sill) * 0.04) for u, z in poly])

    # Solid plane for glass
    low, high = [0, 0, z_sill], [0, 0, z_top]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = u0, u1
    gm.solid(low, high)

    # Interior oiled oak windowsill (top 3.2 cm above WIN_SILL so zero flicker with building sill!)
    if z_spring - z_sill > 1.0:
        low, high = [0, 0, z_sill - 0.045], [0, 0, z_sill + 0.032]
        low[axis], high[axis] = sorted((inner_at, pane_at - inner_sign * 0.02))
        low[1 - axis], high[1 - axis] = u0 - 0.05, u1 + 0.05
        fm.box(low, high, BOARD_T, OAK)


# Build Window 1 (tall street arched window) and Door Arched Transom
arch_window(1, WIN_X[0], WIN_X[1], WIN_SILL, WIN_SPRING, WIN_ARCH, WIN_GLASS_Y, Y1, -1)
arch_window(0, TRANS_Y[0], TRANS_Y[1], TRANS_Z0, TRANS_Z0 + 0.04, TRANS_Z1, 15.922, X1, -1)

# Green door surround panels filling the gap between burgalrystore_sfs opening (1.625 m wide) and our 0.88 x 2.03 clear opening
# Inset cleanly from burgalrystore_sfs jambs (-1.148, 0.757) and header (-0.070) so ZERO coplanar faces AND zero slits!
DOOR_JAMB_X = 15.92
fm.box((X1 + 0.005, DOOR_RAW_Y[0] - 0.11, GROUND - 0.01), (DOOR_JAMB_X + 0.04, DOOR_CLR_Y0, DOOR_RAW_TOP + 0.11), BOARD_T, SAFE_GRN, solid=True)
fm.box((X1 + 0.005, DOOR_CLR_Y1, GROUND - 0.01), (DOOR_JAMB_X + 0.04, DOOR_RAW_Y[1] + 0.11, DOOR_RAW_TOP + 0.11), BOARD_T, SAFE_GRN, solid=True)
fm.box((X1 + 0.005, DOOR_CLR_Y0, DOOR_CLR_TOP), (DOOR_JAMB_X + 0.04, DOOR_CLR_Y1, DOOR_RAW_TOP + 0.11), BOARD_T, SAFE_GRN, solid=True)
# Extra deep seal on left/right door surround meeting burgalrystore_sfs recessed wall (extends past door jamb to block any angled slit!)
fm.box((X1 + 0.005, DOOR_CLR_Y0 - 0.03, GROUND), (DOOR_JAMB_X + 0.10, DOOR_CLR_Y0 + 0.005, DOOR_CLR_TOP + 0.04), BOARD_T, SAFE_GRN)
fm.box((X1 + 0.005, DOOR_CLR_Y1 - 0.005, GROUND), (DOOR_JAMB_X + 0.10, DOOR_CLR_Y1 + 0.03, DOOR_CLR_TOP + 0.04), BOARD_T, SAFE_GRN)
fm.box((X1 + 0.005, DOOR_CLR_Y0 - 0.03, DOOR_CLR_TOP - 0.005), (DOOR_JAMB_X + 0.10, DOOR_CLR_Y1 + 0.03, DOOR_CLR_TOP + 0.04), BOARD_T, SAFE_GRN)
# Slim dark wood trim frame around the door opening inside
fm.box((X1 - 0.025, DOOR_CLR_Y0 - 0.055, F), (X1 + 0.005, DOOR_CLR_Y0, DOOR_CLR_TOP + 0.06), BOARD_T, OAK_DK)
fm.box((X1 - 0.025, DOOR_CLR_Y1, F), (X1 + 0.005, DOOR_CLR_Y1 + 0.055, DOOR_CLR_TOP + 0.06), BOARD_T, OAK_DK)
fm.box((X1 - 0.025, DOOR_CLR_Y0 - 0.055, DOOR_CLR_TOP), (X1 + 0.005, DOOR_CLR_Y1 + 0.055, DOOR_CLR_TOP + 0.06), BOARD_T, OAK_DK)

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging shop door: wood with wire glass (15655), centered in the green arched doorway!
# Hinged at x = 15.88 (just outside the surround face? Wait: hinge sits at DOOR_JAMB_X + 0.055 so it clears the surround both ways!)
main_door = p.door('glass', (DOOR_JAMB_X + 0.055, DOOR_Y0, F), 90)

# Exterior sign above green alley door + projecting street-corner sign facing pedestrians
def ext_sign_panel(parts_pos, width, height, depth, tex, normal_axis, face_sign):
    sw, sh, sd = width, height, depth
    if normal_axis == 0:  # faces +/- x
        x0, x1 = (0.0, sd) if face_sign > 0 else (-sd, 0.0)
        sv = np.array([
            [x0, -sw / 2, 0], [x0, sw / 2, 0], [x0, sw / 2, sh], [x0, -sw / 2, sh],
            [x1, -sw / 2, 0], [x1, sw / 2, 0], [x1, sw / 2, sh], [x1, -sw / 2, sh],
        ], float)
        st = np.array([[0, 3, 2], [0, 2, 1], [4, 5, 6], [4, 6, 7], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
        smat = np.array([1, 1, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1]) if face_sign > 0 else np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
        suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
        if face_sign > 0:
            # Viewed from +x looking -x: -y is LEFT (u=0), +y is RIGHT (u=1)
            suv[4:] = [[0, 1], [1, 1], [1, 0], [0, 0]]
        sn = np.array([[-1, 0, 0]] * 4 + [[1, 0, 0]] * 4, float)
    else:  # faces +/- y
        y0, y1 = (0.0, sd) if face_sign > 0 else (-sd, 0.0)
        sv = np.array([
            [-sw / 2, y0, 0], [sw / 2, y0, 0], [sw / 2, y0, sh], [-sw / 2, y0, sh],
            [-sw / 2, y1, 0], [sw / 2, y1, 0], [sw / 2, y1, sh], [-sw / 2, y1, sh],
        ], float)
        st = np.array([[0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
        smat = np.array([1, 1, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1]) if face_sign > 0 else np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
        suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
        if face_sign > 0:
            # Viewed from +y looking -y: +x is LEFT (u=0), -x is RIGHT (u=1)
            suv[4:] = [[1, 1], [0, 1], [0, 0], [1, 0]]
        sn = np.array([[0, -1, 0]] * 4 + [[0, 1, 0]] * 4, float)
    sday = np.full((8, 4), 255, np.uint8)
    smats = [
        dff.material(tex, (255, 255, 255, 255), (1.0, 0.0, 1.0)),
        dff.material(BOARD_T, (*IRON, 255), (1.0, 0.0, 1.0)),
    ]
    p.wall_sign([dff.Part(sv, st, smat, smats, suv, sn, sday, sday)], parts_pos)


# Sign mounted flush above the green alley door arch
ext_sign_panel((OUT_X + 0.01, DOOR_CY, 0.80), 2.10, 0.52, 0.05, 'ls_ext_sign', 0, 1)
# Sign mounted flat on the street wall (+y) right beside Window 1 corner pointing pedestrians into the alley!
ext_sign_panel((15.20, OUT_Y + 0.01, 0.65), 1.65, 0.62, 0.04, 'ls_corner_sign', 1, 1)

# ---------------------------------------------------------------------------------------------------- cut burgalrystore_sfs
vis_holes = [
    ((X1 - 0.02, DOOR_RAW_Y[0], GROUND + 0.004), (OUT_X + 0.08, DOOR_RAW_Y[1], DOOR_RAW_TOP)),
    ((X1 - 0.02, TRANS_Y[0], TRANS_Z0), (OUT_X + 0.08, TRANS_Y[1], TRANS_Z1)),
    ((WIN_X[0], Y1 - 0.02, WIN_SILL), (WIN_X[1], OUT_Y + 0.08, WIN_ARCH)),
]
col_holes = [
    ((X1 - 0.02, DOOR_RAW_Y[0], GROUND - 0.05), (OUT_X + 0.14, DOOR_RAW_Y[1], DOOR_RAW_TOP + 0.02)),
    ((X1 - 0.02, TRANS_Y[0], TRANS_Z0), (OUT_X + 0.14, TRANS_Y[1], TRANS_Z1 + 0.02)),
    ((WIN_X[0], Y1 - 0.02, WIN_SILL), (WIN_X[1], OUT_Y + 0.14, WIN_ARCH + 0.02)),
]

ROOM = ((X0 - 0.02, Y0 - 0.02, GROUND + 0.005), (X1 + 0.02, Y1 + 0.02, H + 0.04))
parts = []
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Brick reveals framing the cut openings so no hollow edges appear
BRICK_UV = 0.28
parts.append(cut.frame((X1, DOOR_RAW_Y[0], GROUND), (OUT_X, DOOR_RAW_Y[1], DOOR_RAW_TOP), 0, 'ws_altz_wall1', uv=BRICK_UV))
parts.append(cut.frame((X1, TRANS_Y[0], TRANS_Z0), (OUT_X, TRANS_Y[1], TRANS_Z1), 0, 'ws_altz_wall1', uv=BRICK_UV))
parts.append(cut.frame((WIN_X[0], Y1, WIN_SILL), (WIN_X[1], OUT_Y, WIN_ARCH), 1, 'ws_altz_wall1', uv=BRICK_UV))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- safe & locksmith helpers
def make_safe(name, cx, cy, facing, w, d, h, col, double=False, ajar=False, plate=False, tag=None, seed=0):
    """Build a detailed vintage cast-iron safe with recessed door trim, brass dial, spoked wheel handle, and hinges."""
    s = sets.Set(p, name, (cx, cy, F), facing, seed)
    sm = s.mesh
    # In Set local frame, back of safe sits at y = 0, front faces -y into room!
    # Cast-iron body shell
    if ajar:
        # Hollow body so slightly open door reveals real dark painted interior shelves!
        sm.box((-w / 2, -d, 0.0), (-w / 2 + 0.06, 0.0, h), SAFE_T, col)
        sm.box((w / 2 - 0.06, -d, 0.0), (w / 2, 0.0, h), SAFE_T, col)
        sm.box((-w / 2, -d, 0.0), (w / 2, 0.0, 0.08), SAFE_T, col)
        sm.box((-w / 2, -d, h - 0.07), (w / 2, 0.0, h), SAFE_T, col)
        sm.box((-w / 2 + 0.06, -0.06, 0.08), (w / 2 - 0.06, 0.0, h - 0.07), BOARD_T, (28, 32, 28))
        # two interior steel shelves + ledger book & brass padlock sitting inside
        for sz in (h * 0.36, h * 0.66):
            sm.box((-w / 2 + 0.06, -d + 0.12, sz), (w / 2 - 0.06, -0.06, sz + 0.025), STEEL, (104, 108, 110))
        sm.box((-0.14, -d + 0.22, h * 0.36 + 0.025), (0.12, -d + 0.42, h * 0.36 + 0.075), BOARD_T, (112, 46, 38))
        sm.box((0.08, -d + 0.18, h * 0.66 + 0.025), (0.18, -d + 0.26, h * 0.66 + 0.105), STEEL, BRASS)
        # Solid 6-sided vault door swung open ~46 degrees on LEFT hinge (-w/2, -d) so interior shelves & ledger show!
        ang = math.radians(46)
        dw = w - 0.08
        hx, hy = -w / 2 + 0.04, -d
        dx, dy = math.cos(ang), -math.sin(ang)     # along door from hinge to latch edge (+x, -y)
        nx, ny = dy, -dx                           # outward from inner face toward camera (-x, -y)
        t_d = 0.055
        c0, c1 = (hx, hy), (hx + dw * dx, hy + dw * dy)
        z0, z1 = 0.08, h - 0.07
        # p = INNER face (toward shelves), q = OUTER face (shifted +t_d along outward normal toward showroom!)
        p0, p1, p2, p3 = (c0[0], c0[1], z0), (c1[0], c1[1], z0), (c1[0], c1[1], z1), (c0[0], c0[1], z1)
        q0, q1, q2, q3 = (c0[0] + nx * t_d, c0[1] + ny * t_d, z0), (c1[0] + nx * t_d, c1[1] + ny * t_d, z0), \
                         (c1[0] + nx * t_d, c1[1] + ny * t_d, z1), (c0[0] + nx * t_d, c0[1] + ny * t_d, z1)
        dark_col = tuple(max(0, c - 14) for c in col)
        sm.face([q0, q1, q2, q3], (nx, ny, 0), SAFE_T, col)            # outer front face (+n)
        sm.face([p1, p0, p3, p2], (-nx, -ny, 0), SAFE_T, dark_col)     # inner back face (-n)
        sm.face([p1, q1, q2, p2], (dx, dy, 0), STEEL, (120, 124, 122)) # latch edge (+d)
        sm.face([q0, p0, p3, q3], (-dx, -dy, 0), SAFE_T, dark_col)     # hinge edge (-d)
        sm.face([p3, p2, q2, q3], (0, 0, 1), SAFE_T, col)              # top edge (+z)
        sm.face([q0, q1, p1, p0], (0, 0, -1), SAFE_T, dark_col)        # bottom edge (-z)
        # Brass dial & spindle mounted cleanly on the OUTER front face (q) facing the showroom!
        mid_q = ((q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2)
        sm.rod((mid_q[0], mid_q[1], h * 0.56), (mid_q[0] + nx * 0.042, mid_q[1] + ny * 0.042, h * 0.56), 0.052, STEEL, BRASS, sides=10)
        sm.rod((mid_q[0] + nx * 0.042, mid_q[1] + ny * 0.042, h * 0.56), (mid_q[0] + nx * 0.058, mid_q[1] + ny * 0.058, h * 0.56), 0.026, STEEL, IRON, sides=8)
    else:
        sm.box((-w / 2, -d, 0.0), (w / 2, 0.0, h), SAFE_T, col)
        # Subtle recessed plinth & crowned top lip
        sm.box((-w / 2 - 0.015, -d - 0.015, 0.0), (w / 2 + 0.015, 0.0, 0.08), SAFE_T, IRON)
        sm.box((-w / 2 - 0.018, -d - 0.018, h - 0.045), (w / 2 + 0.018, 0.0, h + 0.015), SAFE_T, tuple(max(0, c - 10) for c in col))
        # Cast-iron raised door panel(s)
        sm.box((-w / 2 + 0.05, -d - 0.03, 0.10), (w / 2 - 0.05, -d, h - 0.07), SAFE_T, tuple(min(255, c + 10) for c in col))
        # Brass pinstripe border line
        sm.box((-w / 2 + 0.075, -d - 0.036, 0.13), (w / 2 - 0.075, -d - 0.031, 0.145), STEEL, BRASS_DK)
        sm.box((-w / 2 + 0.075, -d - 0.036, h - 0.115), (w / 2 - 0.075, -d - 0.031, h - 0.10), STEEL, BRASS_DK)

        if double:
            sm.box((-0.01, -d - 0.04, 0.11), (0.01, -d - 0.025, h - 0.08), STEEL, IRON)
            for sx in (-1, 1):
                # Brass dial + spoked vault wheel on each leaf
                wx = sx * (w * 0.22)
                sm.rod((wx, -d - 0.03, h * 0.56), (wx, -d - 0.07, h * 0.56), 0.055, STEEL, BRASS, sides=10)
                sm.rod((wx, -d - 0.07, h * 0.56), (wx, -d - 0.085, h * 0.56), 0.035, STEEL, IRON, sides=8)
                hy = h * 0.42
                sm.rod((wx, -d - 0.03, hy), (wx, -d - 0.095, hy), 0.020, STEEL, BRASS_DK, sides=6)
                for ang_d in (0, 60, 120):
                    a = math.radians(ang_d)
                    dx, dz = 0.085 * math.cos(a), 0.085 * math.sin(a)
                    sm.rod((wx - dx, -d - 0.095, hy - dz), (wx + dx, -d - 0.095, hy + dz), 0.010, STEEL, BRASS, sides=5)
                # heavy barrel hinges
                for hz in (0.28, h - 0.26):
                    hx = sx * (w / 2 - 0.045)
                    sm.rod((hx, -d - 0.04, hz - 0.07), (hx, -d - 0.04, hz + 0.07), 0.022, STEEL, IRON, sides=6)
        else:
            # Single combination dial + T-handle + 2 heavy barrel hinges
            sm.rod((-w * 0.06, -d - 0.03, h * 0.58), (-w * 0.06, -d - 0.068, h * 0.58), 0.052 if h > 1.0 else 0.042, STEEL, BRASS, sides=10)
            sm.rod((-w * 0.06, -d - 0.068, h * 0.58), (-w * 0.06, -d - 0.082, h * 0.58), 0.028, STEEL, IRON, sides=8)
            sm.rod((w * 0.14, -d - 0.03, h * 0.44), (w * 0.14, -d - 0.08, h * 0.44), 0.016, STEEL, BRASS_DK, sides=6)
            sm.rod((w * 0.14 - 0.055, -d - 0.08, h * 0.44), (w * 0.14 + 0.055, -d - 0.08, h * 0.44), 0.013, STEEL, BRASS, sides=6)
            for hz in (0.22, h - 0.22):
                sm.rod((w / 2 - 0.045, -d - 0.038, hz - 0.055), (w / 2 - 0.045, -d - 0.038, hz + 0.055), 0.019, STEEL, IRON, sides=6)

        if plate:
            sm.face([(-w * 0.34, -d - 0.038, h - 0.28), (w * 0.34, -d - 0.038, h - 0.28),
                     (w * 0.34, -d - 0.038, h - 0.17), (-w * 0.34, -d - 0.038, h - 0.17)],
                    (0, -1, 0), 'ls_safe_plate', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
        if tag:
            sm.face([(-0.11, -d - 0.04, h - 0.22), (0.11, -d - 0.04, h - 0.22),
                     (0.11, -d - 0.04, h - 0.11), (-0.11, -d - 0.04, h - 0.11)],
                    (0, -1, 0), tag, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])

    # Compact solid collision box
    if ajar:
        sm.solid((-w / 2, -d - 0.32, 0.0), (w / 2, 0.0, h))
        s.occupies((-w / 2, -d - 0.36, 0.0), (w / 2, 0.0, h))
    else:
        sm.solid((-w / 2, -d - 0.06, 0.0), (w / 2, 0.0, h))
        s.occupies((-w / 2, -d - 0.06, 0.0), (w / 2, 0.0, h))
    sm.make()


def prop(number, x, y, facing, z=F, collide=True):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


# ---------------------------------------------------------------------------------------------------- 1. towering KEY WALL & rolling ladder (North wall X0 = 10.90)
# Spans y = -1.10 to +2.50 (3.60 m wide, completely clear of the west safe row at y = -1.90..-1.18!), z = F+0.16 to F+2.96
kw = sets.Set(p, 'key wall', (X0, 0.70, F), 0, 301)
km = kw.mesh
# Set facing = 0: local +y is world? Wait: in sets.Set, local -y points along `facing`!
# So for facing = 0 (+x into room from X0=10.90), back is at y = 0, front faces -y (= +x in building frame)!
km.box((-1.80, -0.09, 0.16), (1.80, 0.0, 2.98), BOARD_T, OAK_DK)
# Rich pegboard panel with thousands of brass & steel keys
km.face([(-1.74, -0.095, 0.22), (1.74, -0.095, 0.22), (1.74, -0.095, 2.90), (-1.74, -0.095, 2.90)],
        (0, -1, 0), KEYS_T, uv=[(0, 2), (2, 2), (2, 0), (0, 0)])
# 3D wooden vertical divider rails + iron key hooks with real hanging brass key silhouettes for depth!
for lx in (-1.76, -0.58, 0.58, 1.76):
    km.box((lx - 0.03, -0.14, 0.16), (lx + 0.03, 0.0, 3.00), BOARD_T, OAK_DK)
for lz in (0.90, 1.56, 2.22):
    km.box((-1.76, -0.13, lz - 0.025), (1.76, -0.09, lz + 0.025), BOARD_T, OAK)
    for lx in np.linspace(-1.55, 1.55, 13):
        km.rod((lx, -0.09, lz + 0.05), (lx, -0.15, lz + 0.05), 0.008, STEEL, BRASS_DK, sides=4)
        km.box((lx - 0.018, -0.145, lz - 0.08), (lx + 0.018, -0.125, lz + 0.04), STEEL, BRASS if int(lx * 10) % 2 else (178, 182, 184))

# Header sign "KEYS CUT WHILE YOU WAIT" above the pegboard
km.box((-1.36, -0.13, 3.06), (1.36, -0.02, 3.50), BOARD_T, IRON)
km.face([(-1.32, -0.136, 3.10), (1.32, -0.136, 3.10), (1.32, -0.136, 3.46), (-1.32, -0.136, 3.46)],
        (0, -1, 0), 'ls_key_hdr', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])

# Sliding iron track rail + leaning oak rolling ladder
km.rod((-1.80, -0.16, 2.92), (1.80, -0.16, 2.92), 0.022, STEEL, IRON, sides=6)
lad_x = -0.35
for sx in (-0.21, 0.21):
    km.rod((lad_x + sx, -0.56, 0.02), (lad_x + sx, -0.16, 2.90), 0.024, BOARD_T, OAK, sides=6)
    km.rod((lad_x + sx, -0.16, 2.90), (lad_x + sx, -0.16, 2.98), 0.032, STEEL, IRON, sides=8)  # rail wheel
for i in range(9):
    t = (i + 1) / 10.0
    ly = -0.56 + 0.40 * t
    lz = 0.02 + 2.88 * t
    km.box((lad_x - 0.20, ly - 0.035, lz - 0.014), (lad_x + 0.20, ly + 0.035, lz + 0.014), BOARD_T, OAK)

km.solid((-1.80, -0.14, 0.0), (1.80, 0.0, 3.00))
km.solid((lad_x - 0.24, -0.58, 0.0), (lad_x + 0.24, -0.14, 2.2))
kw.occupies((-1.80, -0.58, 0.0), (1.80, 0.0, 3.52))
km.make()

# ---------------------------------------------------------------------------------------------------- 2. key-cutting bench & WIRE SECURITY CAGE (North-East X0..12.85, y = 2.85..7.55)
# Set at (X0, 5.20, F), facing = 0 (+x into room). Local -y goes into room (depth 0..-1.95 -> X=10.90..12.85).
# Local +x is building -y (south toward key wall, 2.35 -> y=2.85), local -x is building +y (north toward street wall, -2.35 -> y=7.55).
cage = sets.Set(p, 'wire cage and bench', (X0, 5.20, F), 0, 302)
cm = cage.mesh

# Customer counter base along the front (local y = -2.10 .. -1.60, leaving a wide 0.94 m clerk's lane!)
cm.box((-2.35, -2.10, 0.0), (2.25, -1.60, 0.94), BOARD_T, BOARD_COL)
cm.box((-2.36, -2.11, 0.0), (2.26, -2.08, 0.12), STEEL, IRON)                        # kickplate
cm.box((-2.37, -2.16, 0.94), (2.28, -1.56, 0.99), FLOOR_T, (132, 92, 58))           # oiled wood counter top

# Front vertical riveted angle-iron posts & wire mesh screen (F+0.99 to F+2.90)
# Pass-through window opening aligned directly with CLERK & PAY at y = 3.55..4.55 (local x = -1.65..-0.65!)
POST_Z = 2.90
for px in (-2.34, -1.65, -0.65, 0.85, 2.24):
    cm.box((px - 0.028, -2.10, 0.99), (px + 0.028, -2.04, POST_Z), STEEL, IRON)
cm.box((-2.35, -2.10, POST_Z - 0.05), (2.26, -2.04, POST_Z), STEEL, IRON)
cm.box((-2.35, -2.10, 1.54), (2.26, -2.04, 1.59), STEEL, IRON)
cm.box((-1.65, -2.13, 0.99), (-0.65, -1.99, 1.01), STEEL, BRASS_DK)                  # brass pass-through tray!


def wire_grid(x0, x1, y_at, z0, z1, axis=1, step=0.14):
    """Crisp thin 3D crossed steel wire security screen — zero alpha sorting issues!"""
    if axis == 1:  # lies in x-z plane at y = y_at
        for ux in np.arange(x0 + step / 2, x1, step):
            cm.rod((ux, y_at, z0), (ux, y_at, z1), 0.0055, STEEL, (108, 112, 116), sides=4)
        for uz in np.arange(z0 + step / 2, z1, step):
            cm.rod((x0, y_at, uz), (x1, y_at, uz), 0.0055, STEEL, (108, 112, 116), sides=4)
    else:          # lies in y-z plane at x = y_at
        for uy in np.arange(x0 + step / 2, x1, step):
            cm.rod((y_at, uy, z0), (y_at, uy, z1), 0.0055, STEEL, (108, 112, 116), sides=4)
        for uz in np.arange(z0 + step / 2, z1, step):
            cm.rod((y_at, x0, uz), (y_at, x1, uz), 0.0055, STEEL, (108, 112, 116), sides=4)


# Front wire screen sections (leaving open pass-through at x = -1.65..-0.65, z = 0.99..1.54!)
wire_grid(-2.32, -1.67, -2.07, 1.01, 1.54, axis=1)
wire_grid(-0.63, 2.22, -2.07, 1.01, 1.54, axis=1)
wire_grid(-2.32, 2.22, -2.07, 1.59, POST_Z - 0.05, axis=1)

# North/street end wire panel (local x = 2.24 -> y = 7.44)
cm.box((2.20, -2.10, 0.0), (2.26, -1.08, 0.94), BOARD_T, BOARD_COL)
cm.box((2.20, -1.12, 0.0), (2.26, -1.06, POST_Z), STEEL, IRON)
cm.box((2.20, -2.10, POST_Z - 0.05), (2.26, -0.02, POST_Z), STEEL, IRON)
wire_grid(-2.05, -1.12, 2.23, 0.99, POST_Z - 0.05, axis=0)

# Brass service bell + "PLEASE RING BELL" card right at the pass-through window (y = 3.55..4.55)
cm.rod((-0.90, -2.01, 0.99), (-0.90, -2.01, 1.015), 0.055, STEEL, IRON, sides=10)
cm.rod((-0.90, -2.01, 1.015), (-0.90, -2.01, 1.062), 0.048, STEEL, BRASS, sides=10, end_radius=0.026)
cm.rod((-0.90, -2.01, 1.062), (-0.90, -2.01, 1.08), 0.012, STEEL, IRON, sides=6)
cm.box((-1.54, -2.07, 0.99), (-1.22, -2.05, 1.15), BOARD_T, IRON,
       faces={'y': dict(texture='ls_bell_card', colour=(255, 255, 255), fit=True)})

# Heavy oil-stained key-cutting workbench along north wall (local +x = building +y/street; starts at x=-1.10 -> y=4.10!)
# Leaves a HUGE 1.10 m wide open entry into the clerk's lane at y = 2.96..4.10!
cm.box((-1.10, -0.66, 0.84), (2.20, 0.0, 0.90), FLOOR_T, (112, 78, 48))
for lx in (-1.02, 0.55, 2.08):
    cm.box((lx, -0.62, 0.0), (lx + 0.08, -0.54, 0.84), STEEL, IRON)
    cm.box((lx, -0.10, 0.0), (lx + 0.08, -0.02, 0.84), STEEL, IRON)
cm.box((-1.04, -0.58, 0.24), (2.14, -0.08, 0.28), BOARD_T, OAK_DK)
# Steel oil drip tray + rag under the key duplicator
cm.box((-0.35, -0.58, 0.90), (0.65, -0.14, 0.916), STEEL, (74, 78, 82))
cm.box((0.76, -0.52, 0.90), (0.94, -0.34, 0.925), BOARD_T, (162, 138, 108))

# Detailed KEY DUPLICATING MACHINE on workbench (local x = 0.12, y = -0.38, z = 0.916)
kx, ky, kz = 0.12, -0.38, 0.916
cm.box((kx - 0.28, ky - 0.16, kz), (kx + 0.28, ky + 0.16, kz + 0.06), STEEL, SAFE_SLT)
cm.rod((kx - 0.18, ky + 0.04, kz + 0.16), (kx - 0.02, ky + 0.04, kz + 0.16), 0.09, STEEL, IRON_MID, sides=10)   # motor
cm.rod((kx + 0.02, ky + 0.04, kz + 0.16), (kx + 0.10, ky + 0.04, kz + 0.16), 0.07, STEEL, (196, 198, 200), sides=12) # cutter wheel
cm.box((kx + 0.06, ky - 0.13, kz + 0.06), (kx + 0.22, ky - 0.02, kz + 0.14), STEEL, BRASS)                   # twin vise carriage
cm.rod((kx + 0.14, ky - 0.14, kz + 0.10), (kx + 0.20, ky - 0.22, kz + 0.10), 0.015, STEEL, IRON, sides=6)    # lever
# Brass shavings pile beside vise
cm.box((kx - 0.06, ky - 0.14, kz), (kx + 0.05, ky - 0.06, kz + 0.014), STEEL, BRASS)

# Bench grinder & oil can on right/north side of workbench (local x = 1.25)
cm.box((1.12, -0.48, 0.90), (1.42, -0.28, 0.95), STEEL, IRON)
cm.rod((1.18, -0.38, 1.06), (1.36, -0.38, 1.06), 0.08, STEEL, (62, 74, 82), sides=10)
cm.rod((1.36, -0.38, 1.06), (1.42, -0.38, 1.06), 0.072, STEEL, (148, 152, 156), sides=10)
cm.rod((0.82, -0.38, 0.90), (0.82, -0.38, 1.02), 0.045, STEEL, COPPER, sides=8)  # copper oil can
cm.rod((0.82, -0.38, 1.02), (0.82, -0.34, 1.12), 0.008, STEEL, BRASS, sides=5)   # spout

# Lock-pinning tray & steel vise on left/south side of workbench (local x = -0.98..-0.40)
cm.box((-0.76, -0.50, 0.90), (-0.40, -0.22, 0.94), STEEL, (118, 86, 54))
for px in (-0.70, -0.62, -0.54, -0.46):
    cm.box((px - 0.025, -0.44, 0.94), (px + 0.025, -0.28, 0.952), STEEL, BRASS)
cm.box((-1.04, -0.54, 0.90), (-0.82, -0.32, 1.04), STEEL, (72, 78, 82))              # cast-iron bench vise
cm.rod((-0.93, -0.60, 0.98), (-0.93, -0.50, 0.98), 0.012, STEEL, IRON, sides=6)

# Back wall key-blank pegboard above workbench
cm.box((-1.90, -0.05, 1.18), (1.90, 0.0, 2.52), BOARD_T, OAK_DK)
cm.face([(-1.86, -0.056, 1.22), (1.86, -0.056, 1.22), (1.86, -0.056, 2.48), (-1.86, -0.056, 2.48)],
        (0, -1, 0), KEYS_T, uv=[(0, 1), (2, 1), (2, 0), (0, 0)])

# Wooden workshop stool tucked far north beside grinder inside the cage (clear of entry and clerk lane!)
stx, sty = 1.78, -1.08
cm.rod((stx, sty, 0.56), (stx, sty, 0.61), 0.18, BOARD_T, OAK, sides=10)
for ang_d in (45, 135, 225, 315):
    a = math.radians(ang_d)
    cm.rod((stx + 0.17 * math.cos(a), sty + 0.17 * math.sin(a), 0.0),
           (stx + 0.11 * math.cos(a), sty + 0.11 * math.sin(a), 0.56), 0.018, STEEL, IRON, sides=5)
cm.solid((stx - 0.18, sty - 0.18, 0.0), (stx + 0.18, sty + 0.18, 0.61))

# Solid collision for counter front, side stub, and workbench (leaving clear 1.10 m entry at south end!)
cm.solid((-2.36, -2.11, 0.0), (2.26, -1.58, 2.90))
cm.solid((2.18, -2.11, 0.0), (2.26, -1.06, 2.90))
cm.solid((-1.10, -0.66, 0.0), (2.20, 0.0, 0.92))
cage.occupies((-2.36, -2.16, 0.0), (2.26, 0.0, 2.92))
cm.make()

# Vintage till (2369 keys at +y in model space; facing = 0 turns +y to -x facing the clerk inside the cage!)
prop(2369, X0 + 1.80, 5.20 - 0.10, 0, z=F + 0.99, collide=False)

# ---------------------------------------------------------------------------------------------------- 3. OLD GREEN SAFES IN ROWS
# West back wall (Y0 = -1.90, facing = 90 -> back at Y0, front faces +y into room)
make_safe('safe_bank_w', 11.62, Y0, 90, w=0.92, d=0.72, h=1.88, col=SAFE_GRN, double=True, plate=True, seed=310)
make_safe('safe_med_w',  12.60, Y0, 90, w=0.68, d=0.62, h=1.30, col=SAFE_OLV, tag='ls_price_650', seed=311)
make_safe('safe_box_w',  13.38, Y0, 90, w=0.58, d=0.54, h=0.86, col=SAFE_SLT, tag='ls_price_290', seed=312)
make_safe('safe_open_w', 14.22, Y0, 90, w=0.72, d=0.62, h=1.42, col=SAFE_GRN, ajar=True, seed=313)

# South wall (X1 = 15.60, facing = 180 -> back at X1, front faces -x into room), past the green door!
make_safe('safe_tall_s1', X1, 1.55, 180, w=0.78, d=0.64, h=1.56, col=SAFE_OLV, double=False, plate=True, seed=314)
make_safe('safe_low_s2',  X1, 2.46, 180, w=0.66, d=0.56, h=1.08, col=SAFE_SLT, seed=315)
make_safe('safe_med_s3',  X1, 5.45, 180, w=0.64, d=0.56, h=1.00, col=SAFE_GRN, seed=316)
make_safe('safe_tall_s4', X1, 6.26, 180, w=0.76, d=0.64, h=1.44, col=SAFE_OLV, plate=True, seed=317)

# Low display plinth & vintage green safes UNDER Window 1 (street wall Y1 = 7.60, max height 0.72 m < sill 0.76 m!)
# Merged with solid collision so neither safes nor plinth clash and no person can walk through them!
plinth = sets.Set(p, 'window plinth', (WIN_CX, Y1, F), 270, 320)
pm = plinth.mesh
pm.box((-0.78, -0.48, 0.0), (0.78, 0.0, 0.24), BOARD_T, OAK_DK)
pm.solid((-0.78, -0.48, 0.0), (0.78, 0.0, 0.72))
# Small antique firebox sitting cleanly ON the plinth (left)
pm.box((-0.64, -0.42, 0.24), (-0.16, -0.04, 0.66), SAFE_T, SAFE_GRN)
pm.rod((-0.40, -0.42, 0.48), (-0.40, -0.46, 0.48), 0.042, STEEL, BRASS, sides=10)
pm.rod((-0.28, -0.42, 0.40), (-0.28, -0.46, 0.40), 0.014, STEEL, BRASS_DK, sides=6)
# Brass-dial table safe sitting cleanly ON the plinth (right)
pm.box((0.08, -0.44, 0.24), (0.60, -0.04, 0.72), SAFE_T, SAFE_SLT)
pm.rod((0.29, -0.44, 0.52), (0.29, -0.48, 0.52), 0.044, STEEL, BRASS, sides=10)
pm.box((0.20, -0.45, 0.62), (0.48, -0.44, 0.68), STEEL, BRASS_DK)
plinth.occupies((-0.78, -0.48, 0.0), (0.78, 0.0, 0.74))
pm.make()

# ---------------------------------------------------------------------------------------------------- 4. padlock display & steel hand truck (South wall y = 3.1..4.9)
disp = sets.Set(p, 'padlock display', (X1, 4.00, F), 180, 330)
dm = disp.mesh
dm.box((-0.94, -0.42, 0.0), (0.94, 0.0, 0.78), BOARD_T, OAK_DK)
dm.box((-0.96, -0.46, 0.78), (0.96, 0.0, 0.83), FLOOR_T, OAK)
# Brass hardware trays on counter top
for tx in (-0.60, -0.18, 0.24, 0.62):
    dm.box((tx - 0.16, -0.34, 0.83), (tx + 0.16, -0.08, 0.88), STEEL, (88, 92, 94))
    dm.box((tx - 0.12, -0.30, 0.88), (tx + 0.12, -0.12, 0.895), STEEL, BRASS if tx > 0 else (176, 180, 184))
# Framed padlock & deadbolt board above counter
dm.box((-0.92, -0.09, 1.04), (0.92, 0.0, 2.02), BOARD_T, OAK_DK)
dm.face([(-0.88, -0.096, 1.08), (0.88, -0.096, 1.08), (0.88, -0.096, 1.98), (-0.88, -0.096, 1.98)],
        (0, -1, 0), PADLOCK_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
dm.solid((-0.96, -0.46, 0.0), (0.96, 0.0, 0.83))
disp.occupies((-0.96, -0.46, 0.0), (0.96, 0.0, 2.05))
dm.make()

# Steel safe-moving hand truck (dolly) parked neatly at south-east corner (clear of safe_tall_s4 at y=6.64 & Window 1 plinth!)
dolly = sets.Set(p, 'hand truck', (X1 - 0.28, 7.06, F), 180, 335)
dl = dolly.mesh
for sx in (-0.16, 0.16):
    dl.rod((sx, -0.04, 0.12), (sx, 0.22, 1.22), 0.020, STEEL, RUST, sides=6)
    dl.rod((sx - 0.025, 0.10, 0.12), (sx + 0.025, 0.10, 0.12), 0.12, STEEL, (30, 30, 28), sides=10)
    dl.rod((sx - 0.032, 0.10, 0.12), (sx + 0.032, 0.10, 0.12), 0.028, STEEL, IRON_MID, sides=6)
for sz in (0.34, 0.64, 0.94):
    ty = -0.04 + 0.26 * ((sz - 0.12) / 1.10)
    dl.box((-0.16, ty - 0.015, sz - 0.015), (0.16, ty + 0.015, sz + 0.015), STEEL, RUST)
dl.box((-0.20, -0.30, 0.0), (0.20, 0.02, 0.028), STEEL, IRON)
dl.solid((-0.20, -0.30, 0.0), (0.20, 0.24, 1.22))
dolly.occupies((-0.20, -0.30, 0.0), (0.20, 0.24, 1.24))
dl.make()

# ---------------------------------------------------------------------------------------------------- 5. wall signs, blueprint, calendar, doormat
def hang(x, y, z, facing, tex, width, height, name):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 340)
    s.mesh.face([(-width / 2, -0.025, z - F - height / 2), (width / 2, -0.025, z - F - height / 2),
                 (width / 2, -0.025, z - F + height / 2), (-width / 2, -0.025, z - F + height / 2)],
                (0, -1, 0), tex, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# Framed dry locksmith joke above the west safe row!
hang(12.60, Y0 + 0.005, F + 2.55, 90, 'ls_joke', 1.65, 0.62, 'joke')
# Pin-tumbler blueprint framed inside the workshop next to the street wall (clear of cage post!)
hang(11.68, Y1 - 0.005, F + 1.80, 270, BLUEPRINT_T, 0.86, 0.86, 'blueprint')
# Hours card & 1992 calendar inside near the green door / padlock board
hang(X1 - 0.005, 0.90, F + 1.62, 180, 'ls_hours', 0.44, 0.44, 'hours')
hang(X1 - 0.005, 4.00, F + 2.48, 180, CAL_T, 0.50, 0.50, 'calendar')

# Rubber ribbed doormat just inside the green door
mats = sets.Set(p, 'doormat', (0, 0, 0), 270, 350)
mats.mesh.face([(X1 - 0.92, DOOR_CY - 0.56, F + 0.005), (X1 - 0.04, DOOR_CY - 0.56, F + 0.005),
                (X1 - 0.04, DOOR_CY + 0.56, F + 0.005), (X1 - 0.92, DOOR_CY + 0.56, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# ---------------------------------------------------------------------------------------------------- 6. long-drop caged bulbs
lamps = sets.Set(p, 'caged bulbs', (0, 0, 0), 270, 360)
lm = lamps.mesh
BULB_SPOTS = [
    (13.20, 0.25, 1.15),    # front lobby & key wall glow
    (13.20, 2.35, 1.15),    # middle showroom
    (13.85, 5.15, 1.15),    # customer side of wire screen
    (11.75, 4.85, 1.38),    # work lamp dropped lower over the key-cutting machine!
    (13.90, 6.85, 1.10),    # near street window corner
]
for lx, ly, drop in BULB_SPOTS:
    bz = H - drop
    lm.rod((lx, ly, bz + 0.14), (lx, ly, H), 0.010, STEEL, IRON, sides=5)              # black drop cord
    lm.rod((lx, ly, bz + 0.06), (lx, ly, bz + 0.15), 0.036, STEEL, BRASS_DK, sides=8)  # brass socket
    # glowing warm amber bulb
    lm.rod((lx, ly, bz - 0.04), (lx, ly, bz + 0.06), 0.042, UPPER_T, (255, 236, 172), sides=8, end_radius=0.026)
    lm.box((lx - 0.032, ly - 0.032, bz - 0.02), (lx + 0.032, ly + 0.032, bz + 0.04), UPPER_T, (255, 244, 198), light=1.8)
    # 3D wire guard cage (top/bottom iron rings + 4 curved guard ribs)
    for rz, rr in ((bz + 0.06, 0.066), (bz - 0.06, 0.072)):
        for i in range(8):
            a0, a1 = 2 * math.pi * i / 8, 2 * math.pi * (i + 1) / 8
            lm.rod((lx + rr * math.cos(a0), ly + rr * math.sin(a0), rz),
                   (lx + rr * math.cos(a1), ly + rr * math.sin(a1), rz), 0.0055, STEEL, IRON, sides=4)
    for i in range(4):
        a = math.pi * i / 2
        lm.rod((lx + 0.066 * math.cos(a), ly + 0.066 * math.sin(a), bz + 0.06),
               (lx + 0.072 * math.cos(a), ly + 0.072 * math.sin(a), bz - 0.06), 0.0055, STEEL, IRON, sides=4)
lm.make()

# ---------------------------------------------------------------------------------------------------- 7. people (3–4 fitting locals)
CLERK = (12.02, 4.05)          # locksmith (WMYMECH 50) standing right behind the pass-through bell & till!
PAY = (13.60, 4.05)            # customer waiting at the pass-through slot

# Customer walk graph from the hidden back corner around the brick wall to the green door and inside the showroom
# Node 1 sits right outside the south-west brick corner so its straight lines to Exit1/Exit2 are completely clear
# AND completely hidden behind burgalrystore_sfs from Node 2, the green door, inside the room, and Window 1!
NODES = [
    (17.8, -9.2),              # 1 outside hidden back corner (goes straight to Exit1/Exit2!)
    (17.6, -1.6),              # 2 alley approach south-west of green door
    (16.8, DOOR_CY),           # 3 doorstep outside
    (14.7, DOOR_CY),           # 4 inside lobby
    (13.8, 1.35),              # 5 center front lobby facing key wall
    (13.60, 3.05),             # 6 approach to wire screen
    (13.60, 4.05),             # 7 pass-through window (PAY)
    (13.60, 5.80),             # 8 looking toward safes / Window 1
    (12.2, 0.35),              # 9 looking at the towering key wall
    (13.4, -0.75),             # 10 inspecting the old green safe row
]
LINKS = '1-2,2-3,3-4,4-5,5-6,6-7,6-8,5-9,4-10'
# Exits tucked behind the back wall of burgalrystore_sfs — totally out of sight from door, alley, and Window 1!
EXITS = [(14.2, -10.8), (12.2, -10.8)]
SPOTS = [(7, 90), (9, 90), (10, 180), (8, 270)]

ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, GROUND - 0.1), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.LocksmithSF]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.LocksmithSF]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=22,48
Clerk=50, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=7, %.0f
''' % (box, ANGLE % 360, node(13.3, 2.8), *local(*CLERK, F + 1.0), turn(270), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(90))

CROWD = [
    (58, (11.82, -0.78), 180, 'COP_AMBIENT, Copbrowse_loop'),     # older local inspecting the tall double-door safe (clear of node 3-9!)
    (234, (14.34, 4.00), 270, 'COP_AMBIENT, Copbrowse_loop'),     # customer browsing the padlock display board (clear of node 6-8!)
]
p.ini += '\n[Crowd.LocksmithSF]\nRadius=45\nCenter=%s\n' % node(13.3, 2.8) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- 8. openings, goals & eyes
p.street = local(18.5, DOOR_CY, F + 0.5)
p.opening((X1, DOOR_CLR_Y0, F), (16.00, DOOR_CLR_Y1, DOOR_CLR_TOP), axis=0)
p.opening((X1, TRANS_Y[0], TRANS_Z0), (16.086, TRANS_Y[1], TRANS_Z1), axis=0)
p.opening((WIN_X[0], Y1, WIN_SILL), (WIN_X[1], 8.258, WIN_ARCH), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'green door inside': (14.55, DOOR_CY),
    'alley outside': (17.20, DOOR_CY),
    'key wall': (12.25, 0.45),
    'safe row west': (12.75, -0.55),
    'wire screen front': PAY,
    'behind counter': CLERK,
    'cutting bench': (12.02, 5.05),
    'padlock board': (14.20, 4.00),
    'street window': (14.10, 6.25),
    'south safes': (14.25, 2.00),
}.items()}

EYES = [local(*q) for q in (
    (14.6, DOOR_CY, F + 1.65),
    (13.6, 0.4, F + 1.65),
    (13.6, 2.8, F + 1.65),
    (13.6, 4.8, F + 1.65),
    (14.0, 6.2, F + 1.65),
    (12.2, 4.2, F + 1.65),
    (12.2, 5.8, F + 1.65),
    (12.4, -0.4, F + 1.65),
    (14.1, 2.0, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((20.2, 16.2, F + 2.0), (14.4, 3.2, F + 1.8), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((13.3, 2.8, 16.5), (13.3, 2.82, F), (1280, 800), 50, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((15.05, -0.10, F + 1.72), (11.55, 3.65, F + 1.48), (1280, 800), 80)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((14.20, 6.75, F + 1.72), (12.15, -0.60, F + 1.38), (1280, 800), 78)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    door_ext = look((21.8, -0.20, F + 1.70), (16.1, -0.20, F + 1.55), (1280, 800), 56)
    door_ext.save(os.path.join(folder, 'door_ext.png'))
    bench = look((12.35, 3.10, F + 1.62), (11.20, 5.85, F + 1.15), (1280, 800), 74)
    bench.save(os.path.join(folder, 'bench.png'))
    safes = look((13.65, 1.85, F + 1.65), (12.60, -1.60, F + 1.15), (1280, 800), 74)
    safes.save(os.path.join(folder, 'safes.png'))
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
