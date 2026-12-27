"""Hotel Rosemont (est. 1924): the faded lobby of an old twenties hotel in holbuild04_law on Vinewood Boulevard, Los Santos.

Uses the west recessed storefront bay and the adjoining far-west night-entry door (east storefront bay left intact because
holbuild04_law is shared=True). Features dark mahogany columns and coffered beams over aged parchment plaster, full-height faded
olive-gold damask wallpaper, a worn red-and-gold lobby carpet over warm travertine stone, three dusty two-tier brass chandeliers,
a mahogany-and-green-marble reception desk with 30 real pigeonholes, brass room keys and service bell, a dead iron-gate lift with
stuck floor dial, a coin-operated cigarette machine with fictional 1992 packs, tall parlor palms in brass-banded urns, deep
leather and floral wingback armchairs with two permanent guests reading newspapers, a standing brass ashtray, cast-iron radiator,
vintage wall payphone, battered luggage, and a stairwell door.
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

p = Place('OldHotelLS', 'holbuild04_law', (1038, -1167), 102440, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of holbuild04_law (aligned with world axes, ANGLE = 0):
# Sidewalk road_lawn19 (starpave_law) at z = -3.74 along north front (y = 8.72).
# Recessed entry slabs at z = -3.74..-3.72 (west bay) and -3.73 (far-west door).
# Upper building ledge starts at z = 0.21..0.24. Awning bottom at z = -0.75.
# Neighbour holsign03n_law at x <= -8.26. Neighbour melrose09_law pokes into y <= -7.94 up to z = -0.50.
F, H = -3.64, 0.16                    # 10 cm step above sidewalk; grand 3.80 m lobby ceiling
X0, X1 = -8.05, 0.85                  # 8.90 m wide (west wall to pier between west & east storefront bays)
Y0, Y1 = -1.60, 7.55                  # 9.15 m main depth (plus real front bays extending to y = 8.70)

# Exact outer storefront geometry measured from holbuild04_law (holshop_law):
BAY_Z0, BAY_Z1 = F, -0.80             # 5 cm below awning bottom (-0.75) -> zero z-fighting
DOOR_M_X0, DOOR_M_X1 = -3.03, -1.83   # recessed main entrance (1.20 m wide) at y = 7.72
DOOR_M_C = (DOOR_M_X0 + DOOR_M_X1) / 2  # -2.43
DOOR_M_Y = 7.68
PORTAL_W = 0.95
MAIN_HINGE_X = DOOR_M_C - PORTAL_W / 2  # -2.905
MAIN_END_X = DOOR_M_C + PORTAL_W / 2    # -1.955
DOOR_M_H = F + 2.10                   # portal door is 0.95 x 2.10 m

# Far-west side/night-entry door: x = -7.52..-6.22, y = 8.45, door z = -3.73..-1.66, transom z = -1.23..-0.76
DOOR_W_X0, DOOR_W_X1 = -7.52, -6.22
DOOR_W_C = (DOOR_W_X0 + DOOR_W_X1) / 2  # -6.87
DOOR_W_Y = 8.46
SIDE_HINGE_X = DOOR_W_C - PORTAL_W / 2  # -7.345
SIDE_END_X = DOOR_W_C + PORTAL_W / 2    # -6.395
SIDE_H = F + 1.92                     # panel_low is 0.95 x 1.92 m -> fits inside concrete lintel (-1.66)
DOOR_W_Z1 = -1.66

# ---------------------------------------------------------------------------------------------------- fonts & textures
def font(size, name='georgiab'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def add_noise(arr, sigma, seed):
    rng = np.random.RandomState(seed)
    return np.clip(arr + rng.normal(0, sigma, arr.shape[:2] + (1,)), 0, 255).astype(np.uint8)


# 1. Warm aged cream-taupe travertine floor stone (muted low-contrast, NOT checkerboard)
marb = np.full((256, 256, 3), (174, 162, 140), float)
rng = np.random.RandomState(101)
yy, xx = np.mgrid[0:256, 0:256].astype(float)
vein = np.sin(xx * 0.045 + np.sin(yy * 0.03) * 2.4) * 7 + np.cos(yy * 0.06 - xx * 0.025) * 5
marb += vein[..., None]
for tx in range(4):
    for ty in range(4):
        marb[ty * 64:(ty + 1) * 64, tx * 64:(tx + 1) * 64] += rng.uniform(-9, 9)
for g in range(0, 256, 64):
    marb[g:g + 2, :] -= 34
    marb[:, g:g + 2] -= 34
MARBLE_T = p.texture('oh_marble', Image.fromarray(add_noise(marb, 4.5, 102)), plain=True)

# 2. Faded red & tarnished gold Persian hotel carpet (512x512, worn foot traffic path!)
carp = Image.new('RGB', (512, 512), (104, 28, 30))
dc = ImageDraw.Draw(carp)
GOLD = (176, 142, 74)
GOLD_DIM = (132, 102, 54)
DARK_RED = (72, 18, 22)
CREAM_W = (188, 172, 134)
dc.rectangle((0, 0, 511, 511), outline=DARK_RED, width=18)
dc.rectangle((18, 18, 493, 493), outline=GOLD, width=8)
dc.rectangle((34, 34, 477, 477), outline=DARK_RED, width=18)
for i in range(44, 470, 26):
    for bx, by in ((i, 42), (i, 469), (42, i), (469, i)):
        dc.polygon([(bx, by - 7), (bx + 7, by), (bx, by + 7), (bx - 7, by)], fill=GOLD_DIM)
dc.rectangle((56, 56, 455, 455), outline=GOLD_DIM, width=4)
for gx in range(74, 440, 32):
    for gy in range(74, 440, 32):
        dc.polygon([(gx, gy - 9), (gx + 9, gy), (gx, gy + 9), (gx - 9, gy)], outline=(124, 40, 38))
        dc.ellipse((gx - 2, gy - 2, gx + 2, gy + 2), fill=GOLD_DIM)
dc.polygon([(256, 108), (376, 256), (256, 404), (136, 256)], fill=DARK_RED, outline=GOLD, width=6)
dc.polygon([(256, 144), (344, 256), (256, 368), (168, 256)], fill=(122, 34, 32), outline=GOLD_DIM, width=4)
dc.polygon([(256, 186), (308, 256), (256, 326), (204, 256)], fill=(44, 52, 46), outline=CREAM_W, width=3)
dc.ellipse((234, 234, 278, 278), fill=GOLD_DIM, outline=DARK_RED, width=3)
for cx, cy, sx, sy in ((58, 58, 1, 1), (453, 58, -1, 1), (58, 453, 1, -1), (453, 453, -1, -1)):
    dc.polygon([(cx, cy), (cx + sx * 86, cy), (cx, cy + sy * 86)], fill=DARK_RED, outline=GOLD_DIM)
    dc.polygon([(cx, cy), (cx + sx * 50, cy), (cx, cy + sy * 50)], fill=(44, 52, 46), outline=GOLD)
ca = np.asarray(carp, float)
cy, cx = np.mgrid[0:512, 0:512].astype(float)
weave = (np.sin(cx * 1.4) + np.cos(cy * 1.4)) * 4.0
wear = np.exp(-((cx - 256) / 110.0) ** 2) * (0.14 + 0.08 * np.sin(cy * 0.025))
ca = ca * (1.0 - wear[..., None]) + np.array([154, 134, 114]) * wear[..., None] + weave[..., None]
CARPET_T = p.texture('oh_carpet', Image.fromarray(add_noise(ca, 5.5, 103)))

# 3. Full-height faded olive-gold 1920s damask wallpaper
dm_img = Image.new('RGB', (256, 256), (132, 122, 92))
dd = ImageDraw.Draw(dm_img)
for row in range(4):
    for col in range(4):
        ox = col * 64 + (32 if row % 2 else 0)
        oy = row * 64
        for dx in (0, -256):
            cx_, cy_ = ox + dx, oy + 32
            dd.ellipse((cx_ - 14, cy_ - 20, cx_ + 14, cy_ + 20), outline=(108, 98, 70), width=3)
            dd.polygon([(cx_, cy_ - 24), (cx_ + 18, cy_), (cx_, cy_ + 24), (cx_ - 18, cy_)], outline=(146, 136, 104))
            dd.ellipse((cx_ - 6, cy_ - 8, cx_ + 6, cy_ + 8), fill=(116, 106, 78))
            dd.ellipse((cx_ - 2, cy_ - 14, cx_ + 2, cy_ - 10), fill=(148, 138, 102))
            dd.ellipse((cx_ - 2, cy_ + 10, cx_ + 2, cy_ + 14), fill=(148, 138, 102))
for sx in range(0, 256, 32):
    dd.line((sx, 0, sx, 255), fill=(118, 109, 82), width=2)
da = np.asarray(dm_img, float)
dy_g = np.linspace(0, 1, 256)[:, None, None]
da *= (0.86 + 0.16 * np.sin(dy_g * math.pi))
DAMASK_T = p.texture('oh_damask', Image.fromarray(add_noise(da, 4.0, 104)), plain=True)

# 4. Aged parchment/ivory plaster ceiling (NOT gun_ceiling1128)
ceil = np.full((256, 256, 3), (206, 194, 168), float)
yc, xc = np.mgrid[0:256, 0:256].astype(float)
stain = np.sin(xc * 0.04) * np.cos(yc * 0.05) * 9 + np.sin((xc + yc) * 0.03) * 6
ceil += stain[..., None]
ce_img = Image.fromarray(add_noise(ceil, 4.5, 105))
dce = ImageDraw.Draw(ce_img)
dce.line((38, 12, 82, 70, 118, 96, 152, 138), fill=(172, 160, 136), width=1)
CEIL_T = p.texture('oh_ceil', ce_img, plain=True)

# 5. Seamless dark aged mahogany wood (periodic in BOTH x and y -> zero seam on tall columns!)
mh = np.full((128, 256, 3), (78, 44, 28), float)
ym, xm = np.mgrid[0:256, 0:128].astype(float)
mh = np.full((256, 128, 3), (78, 44, 28), float)
grain = (np.sin(xm * (2 * math.pi / 128) * 9 + np.sin(ym * (2 * math.pi / 256) * 2) * 2.2) * 7
         + np.sin(xm * (2 * math.pi / 128) * 21) * 3)
mh += grain[..., None]
MAHOG_T = p.texture('oh_mahog', Image.fromarray(add_noise(mh, 2.8, 106)), plain=True)

# 6. Green-veined marble for reception desk top
gm = np.full((128, 128, 3), (38, 62, 50), float)
yg, xg = np.mgrid[0:128, 0:128].astype(float)
gvein = np.maximum(0, np.sin(xg * 0.09 + np.sin(yg * 0.08) * 2.8) - 0.55) * 145
gm[:, :, 0] += gvein * 0.85
gm[:, :, 1] += gvein * 0.95
gm[:, :, 2] += gvein * 0.78
GMARBLE_T = p.texture('oh_gmarble', Image.fromarray(add_noise(gm, 3.0, 107)), plain=True)

# 7. Tarnished brass & dusty wrought iron
br = np.full((64, 64, 3), (178, 142, 68), float)
BRASS_T = p.texture('oh_brass', Image.fromarray(add_noise(br, 6.0, 108)), plain=True)
ir = np.full((64, 64, 3), (48, 46, 44), float)
IRON_T = p.texture('oh_iron', Image.fromarray(add_noise(ir, 5.0, 109)), plain=True)

# 8. Alpha-cutout indoor parlor palm frond (256x256 RGBA)
pf = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
dp = ImageDraw.Draw(pf)
dp.polygon([(123, 254), (133, 254), (129, 10), (127, 10)], fill=(64, 82, 42, 255))
for i in range(15):
    t = i / 14.0
    by = 236 - t * 212
    reach = math.sin(t * math.pi * 0.92 + 0.18) * 112
    for side in (-1, 1):
        tx = 128 + side * reach
        ty = by - 22 + t * 8
        shade = int(58 + (i % 3) * 10 - t * 10)
        leaf_col = (shade - 10, shade + 24, shade - 22, 255)
        poly = [(128, by + 5), (128 + side * reach * 0.52, by - 14), (tx, ty), (128 + side * reach * 0.45, by - 2)]
        dp.polygon(poly, fill=leaf_col)
dp.polygon([(125, 28), (128, 2), (131, 28)], fill=(56, 84, 40, 255))
PALM_T = p.texture('oh_palm', pf, plain=True)

# 9. Vintage 1992 newspaper front page
np_img = Image.new('RGB', (256, 256), (222, 214, 194))
dn = ImageDraw.Draw(np_img)
dn.rectangle((6, 6, 249, 249), outline=(72, 68, 60), width=2)
dn.text((128, 24), 'LOS SANTOS GAZETTE', font=font(18, 'georgiab'), fill=(36, 32, 28), anchor='mm')
dn.line((16, 38, 240, 38), fill=(48, 44, 38), width=2)
dn.text((128, 48), 'VINEWOOD EDITION  -  SUMMER 1992  -  25c', font=font(9, 'arial'), fill=(72, 66, 58), anchor='mm')
dn.line((16, 56, 240, 56), fill=(48, 44, 38), width=1)
dn.text((128, 76), 'HEAT WAVE CONTINUES', font=font(17, 'arialbd'), fill=(32, 28, 26), anchor='mm')
dn.rectangle((18, 96, 134, 168), fill=(112, 108, 98), outline=(54, 50, 46))
dn.rectangle((28, 128, 124, 162), fill=(76, 74, 68))
dn.ellipse((58, 106, 94, 136), fill=(158, 152, 140))
for col_x, y0 in ((144, 98), (196, 98), (18, 178), (74, 178), (132, 178), (190, 178)):
    for ly in range(y0, 242, 7):
        dn.line((col_x, ly, col_x + 44, ly), fill=(88, 82, 74), width=2)
NEWS_T = p.texture('oh_paper', np_img)

# 10. Cigarette machine display front (fictional 1992 brands)
cig = Image.new('RGB', (256, 256), (48, 34, 32))
dcg = ImageDraw.Draw(cig)
dcg.rectangle((0, 0, 255, 48), fill=(122, 34, 32))
dcg.text((128, 20), 'CIGARETTES', font=font(28, 'georgiab'), fill=(238, 212, 142), anchor='mm')
dcg.text((128, 39), 'EXACT CHANGE  $2.25  PER PACK', font=font(10, 'arialbd'), fill=(232, 224, 206), anchor='mm')
dcg.rectangle((8, 56, 247, 248), fill=(214, 204, 182), outline=(146, 122, 76), width=4)
packs = [
    ('REDWOOD', (158, 38, 36), (242, 232, 208)), ('GOLD', (188, 148, 52), (42, 30, 22)),
    ('SUNSET', (198, 96, 42), (244, 236, 216)), ('PACIFIC', (42, 78, 118), (240, 236, 224)),
    ('MENTHOL', (48, 112, 76), (240, 242, 232)), ('METRO', (56, 56, 66), (236, 204, 118)),
    ('VALLEY', (114, 62, 44), (242, 232, 208)), ('CROWN', (98, 36, 78), (238, 212, 142)),
    ('COAST', (66, 118, 134), (242, 240, 230)), ('CLASSIC', (142, 128, 98), (38, 32, 26)),
]
for idx, (label, bg, fg) in enumerate(packs):
    r, c = divmod(idx, 5)
    x0, y0 = 16 + c * 46, 72 + r * 86
    dcg.rectangle((x0, y0, x0 + 40, y0 + 68), fill=bg, outline=(58, 48, 42), width=2)
    dcg.rectangle((x0 + 3, y0 + 3, x0 + 37, y0 + 18), fill=(238, 232, 216))
    dcg.text((x0 + 20, y0 + 43), label, font=font(7, 'arialbd'), fill=fg, anchor='mm')
    dcg.rectangle((x0 + 10, y0 + 70, x0 + 30, y0 + 78), fill=(48, 46, 44))
CIG_T = p.texture('oh_cigfront', cig)

# 11. Vintage brass lobby wall clock (set at 4:15)
clk = Image.new('RGB', (256, 256), (178, 142, 68))
dck = ImageDraw.Draw(clk)
dck.ellipse((12, 12, 243, 243), fill=(232, 222, 194), outline=(92, 68, 32), width=8)
dck.ellipse((24, 24, 231, 231), outline=(66, 52, 34), width=2)
for i, n in enumerate(('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
    a = math.radians(i * 30 - 90)
    dck.text((128 + math.cos(a) * 82, 128 + math.sin(a) * 82), n, font=font(20, 'georgiab'), fill=(38, 32, 26), anchor='mm')
dck.line((128, 128, 182, 142), fill=(32, 28, 24), width=8)
dck.line((128, 128, 204, 128), fill=(32, 28, 24), width=5)
dck.ellipse((119, 119, 137, 137), fill=(116, 86, 38))
dck.text((128, 166), 'ROSEMONT', font=font(10, 'georgiab'), fill=(92, 74, 48), anchor='mm')
CLOCK_T = p.texture('oh_clock', clk)

# 12. Semi-circular elevator floor dial (stuck at 3)
dl = Image.new('RGB', (256, 128), (64, 46, 32))
ddl = ImageDraw.Draw(dl)
ddl.pieslice((16, 16, 240, 240), 180, 360, fill=(216, 198, 146), outline=(178, 142, 68), width=6)
for i, lbl in enumerate(('L', '2', '3', '4', '5')):
    a = math.radians(196 + i * 37)
    ddl.text((128 + math.cos(a) * 86, 122 + math.sin(a) * 86), lbl, font=font(22, 'georgiab'), fill=(38, 30, 24), anchor='mm')
ddl.line((128, 122, 128, 52), fill=(122, 28, 26), width=6)
ddl.ellipse((116, 110, 140, 134), fill=(178, 142, 68))
DIAL_T = p.texture('oh_liftdial', dl)


# 13. Signs & plaques (power-of-two dimensions!)
def sign_tex(name, size, bg, lines, border, face='georgiab'):
    w, h = size
    im = Image.new('RGB', size, bg)
    dr = ImageDraw.Draw(im)
    if border:
        dr.rectangle((6, 6, w - 7, h - 7), outline=border, width=max(3, h // 28))
        dr.rectangle((14, 14, w - 15, h - 15), outline=border, width=1)
    for y, txt, tall, col in lines:
        s = int(tall * h)
        while s > 8 and dr.textlength(txt, font=font(s, face)) > 0.84 * w:
            s -= 1
        dr.text((w / 2, y * h), txt, font=font(s, face), fill=col, anchor='mm')
    return p.texture(name, im)


OUTORDER_T = sign_tex('oh_outorder', (256, 128), (222, 206, 162), [
    (0.36, 'OUT OF ORDER', 0.25, (124, 30, 28)),
    (0.70, 'USE STAIRS', 0.18, (46, 38, 30)),
], (136, 118, 86), 'arialbd')

RATES_T = sign_tex('oh_rates', (256, 256), (56, 34, 24), [
    (0.18, 'HOTEL ROSEMONT', 0.14, (214, 178, 92)),
    (0.36, 'ROOMS  DAY OR WEEK', 0.08, (226, 214, 184)),
    (0.54, 'Single  $28 / Night', 0.10, (226, 214, 184)),
    (0.70, 'Weekly  $140  -  No Checks', 0.08, (206, 184, 128)),
    (0.86, 'Key Deposit  $5.00', 0.08, (206, 184, 128)),
], (178, 142, 68), 'georgiab')

EXT_SIGN_T = sign_tex('oh_ext_sign', (512, 128), (76, 24, 26), [
    (0.40, 'HOTEL ROSEMONT', 0.44, (224, 188, 96)),
    (0.78, 'EST. 1924  -  TRANSIENT & PERMANENT', 0.14, (226, 214, 182)),
], (196, 158, 78), 'georgiab')

NIGHT_SIGN_T = sign_tex('oh_night', (256, 128), (58, 36, 24), [
    (0.36, 'NIGHT ENTRY', 0.24, (216, 180, 94)),
    (0.70, 'RING DESK BELL', 0.17, (226, 216, 188)),
], (178, 142, 68), 'georgiab')

STAIRS_T = sign_tex('oh_stairs', (256, 128), (56, 36, 24), [
    (0.50, 'STAIRS  2-5', 0.30, (218, 182, 94)),
], (178, 142, 68), 'georgiab')

RECEP_T = sign_tex('oh_recep', (256, 64), (56, 34, 24), [
    (0.50, 'RECEPTION', 0.46, (226, 190, 98)),
], (192, 154, 72), 'georgiab')

# 14. Open Guest Register ledger
ld = Image.new('RGB', (256, 256), (68, 38, 28))
dld = ImageDraw.Draw(ld)
dld.rectangle((10, 10, 124, 246), fill=(228, 218, 192))
dld.rectangle((132, 10, 246, 246), fill=(228, 218, 192))
dld.text((67, 28), 'REGISTER', font=font(11, 'georgiab'), fill=(62, 48, 38), anchor='mm')
dld.text((189, 28), 'ROOM', font=font(11, 'georgiab'), fill=(62, 48, 38), anchor='mm')
for ly in range(46, 236, 16):
    dld.line((18, ly, 116, ly), fill=(176, 168, 148), width=1)
    dld.line((140, ly, 238, ly), fill=(176, 168, 148), width=1)
    if ly < 176:
        dld.line((22, ly - 5, 92 + (ly % 18), ly - 5), fill=(48, 56, 86), width=2)
        dld.text((186, ly - 5), str(201 + (ly // 16)), font=font(9, 'arial'), fill=(48, 56, 86), anchor='mm')
LEDGER_T = p.texture('oh_ledger', ld)

# 15. Payphone face
pp = Image.new('RGB', (128, 256), (46, 48, 50))
dpp = ImageDraw.Draw(pp)
dpp.rectangle((14, 16, 114, 66), fill=(216, 206, 182), outline=(146, 148, 152), width=3)
dpp.text((64, 34), 'TELEPHONE', font=font(12, 'arialbd'), fill=(36, 36, 38), anchor='mm')
dpp.text((64, 54), 'LOCAL  25c', font=font(9, 'arial'), fill=(92, 34, 30), anchor='mm')
dpp.rectangle((22, 86, 106, 168), fill=(156, 160, 164))
for r in range(4):
    for c in range(3):
        bx, by = 34 + c * 24, 96 + r * 16
        dpp.rectangle((bx, by, bx + 16, by + 11), fill=(42, 42, 46))
dpp.rectangle((28, 186, 72, 236), fill=(28, 28, 30))
PAYPHONE_T = p.texture('oh_payphone', pp)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'lobby shell', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255), fit=False):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light, fit=fit)


def wall_seg(p0, p1, z0, z1, normal, texture=DAMASK_T, tile_sz=1.35, colour=(248, 240, 224), skirt=True, cornice=True):
    """Vertical interior wall segment from 2D point p0 to p1, z0..z1, facing normal (nx, ny, 0)."""
    m.face([(p0[0], p0[1], z0), (p1[0], p1[1], z0), (p1[0], p1[1], z1), (p0[0], p0[1], z1)],
           normal, texture, colour, tile_sz)
    nx, ny = normal[0], normal[1]
    if skirt:
        m.face([(p0[0] + nx * 0.02, p0[1] + ny * 0.02, z0), (p1[0] + nx * 0.02, p1[1] + ny * 0.02, z0),
                (p1[0] + nx * 0.02, p1[1] + ny * 0.02, z0 + 0.18), (p0[0] + nx * 0.02, p0[1] + ny * 0.02, z0 + 0.18)],
               normal, MAHOG_T, (215, 195, 180), 0.9)
    if cornice:
        m.face([(p0[0] + nx * 0.04, p0[1] + ny * 0.04, z1 - 0.20), (p1[0] + nx * 0.04, p1[1] + ny * 0.04, z1 - 0.20),
                (p1[0] + nx * 0.04, p1[1] + ny * 0.04, z1), (p0[0] + nx * 0.04, p0[1] + ny * 0.04, z1)],
               normal, MAHOG_T, (205, 185, 170), 0.9)


# Base floor covering main lobby + front window bays + far-west door vestibule (stops 2 cm inside stucco face!)
flat(X0, Y0, X1, Y1, F, True, MARBLE_T, 1.35)
flat(X0, Y1, -5.37, 8.46, F, True, MARBLE_T, 1.35)          # far-west vestibule floor
flat(-5.37, Y1, 0.47, 8.70, F, True, MARBLE_T, 1.35)         # west storefront bay floor
flat(DOOR_W_X0, 8.44, DOOR_W_X1, 8.70, F, True, MARBLE_T, 1.0)
flat(DOOR_M_X0, DOOR_M_Y, DOOR_M_X1, 7.75, F, True, MARBLE_T, 1.0)
# Solid stone threshold risers sealing sidewalk (-3.74) to lobby floor (F = -3.64) beneath both doors
m.box((DOOR_W_X0 - 0.04, 8.44, -3.76), (DOOR_W_X1 + 0.04, 8.718, F), MARBLE_T, (186, 174, 154), solid=True)
m.box((DOOR_M_X0 - 0.02, DOOR_M_Y - 0.02, -3.76), (DOOR_M_X1 + 0.02, 7.75, F), MARBLE_T, (186, 174, 154), solid=True)

# Main ceiling + vestibule ceiling + bay soffit (bottom at -0.80, top at -0.71 -> seals tightly with header!)
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 2.2, light=1.08)
flat(X0, Y1, -5.37, 8.48, H, False, CEIL_T, 2.2, light=1.0)
m.box((-5.42, Y1 - 0.06, BAY_Z1), (0.52, 8.70, -0.70), MAHOG_T, (206, 186, 166), solid=True)

# Floor collision slab (thick solid base beneath room + recessed bays)
m.solid((X0 - 0.15, Y0 - 0.15, F - 0.18), (X1 + 0.15, 8.72, F))

# Perimeter walls (west, south, east) + thick outer solid boxes behind visual faces
wall_seg((X0, Y0), (X0, 8.46), F, H, (1, 0, 0))
wall_seg((X1, Y0), (X1, Y1), F, H, (-1, 0, 0))
wall_seg((X0, Y0), (X1, Y0), F, H, (0, 1, 0))

# North interior walls & invisible solids (preserving original weathered cream stucco piers outside!)
# 1. Far-west corner wall (-8.05..-7.52 at y = 8.46)
wall_seg((X0, 8.46), (DOOR_W_X0, 8.46), F, H, (0, -1, 0))
m.solid((X0 - 0.12, 8.46, F), (DOOR_W_X0, 8.74, H))
# 2. Far-west door header / lintel soffit / transom header (pulled inside stucco y=8.718!)
m.box((DOOR_W_X0 - 0.04, 8.42, -1.66), (DOOR_W_X1 + 0.04, 8.718, -1.23), MAHOG_T, (196, 176, 158), solid=True)
wall_seg((DOOR_W_X0, 8.44), (DOOR_W_X1, 8.44), -0.76, H, (0, -1, 0), skirt=False, cornice=True)
m.box((DOOR_W_X0 - 0.04, 8.40, -0.77), (DOOR_W_X1 + 0.04, 8.718, H + 0.02), MAHOG_T, (192, 172, 154), solid=True, skip='Y')
# 3. Pier between far-west door and west storefront bay (-6.22..-5.37) — sealed BOTH sides (zero sky sliver!)
wall_seg((DOOR_W_X1, 8.46), (-5.37, 8.46), F, H, (0, -1, 0))
m.solid((DOOR_W_X1, 8.46, F), (-5.37, 8.72, H))
# Return wall sealing west vestibule east edge (-x face!) AND bay west edge (+x face!) from y=7.55..8.70!
m.box((-5.40, Y1 - 0.02, F), (-5.35, 8.69, H + 0.02), DAMASK_T, (242, 234, 218), solid=True)
# 4. East pier beside west storefront bay (0.47..0.85) — sealed box behind stucco face!
m.box((0.45, Y1 - 0.02, F), (0.50, 8.69, H + 0.02), DAMASK_T, (242, 234, 218), solid=True)
wall_seg((0.47, Y1), (X1, Y1), F, H, (0, -1, 0))
m.solid((0.47, Y1, F), (X1 + 0.12, 8.72, H))
# 5. Header panel above the storefront bay windows (DOUBLE-SIDED box seals inside & outside cleanly!)
m.box((-5.40, Y1, BAY_Z1), (0.50, Y1 + 0.10, H), DAMASK_T, (244, 236, 220), solid=True)
m.box((-5.40, Y1, H - 0.20), (0.50, Y1 + 0.02, H), MAHOG_T, (205, 185, 170))
m.solid((-5.37, Y1, -0.71), (0.47, 8.70, H + 0.02))
# Backing behind blue awning (pulled 3.5 cm inside stucco y=8.72 so zero z-fighting) seals upward rays
m.box((-5.40, 8.64, -0.74), (0.50, 8.69, H), MAHOG_T, (186, 166, 148))

# Outer wall collision backs (slightly behind interior damask faces)
m.solid((X0 - 0.12, Y0 - 0.12, F), (X0, 8.55, H))
m.solid((X1, Y0 - 0.12, F), (X1 + 0.12, Y1 + 0.12, H))
m.solid((X0 - 0.12, Y0 - 0.12, F), (X1 + 0.12, Y0, H))

# Decorative dark mahogany pilasters dividing the damask walls into twenties bays
for py in (1.55, 5.05):
    m.box((X0, py - 0.12, F), (X0 + 0.07, py + 0.12, H), MAHOG_T, (215, 195, 180))
    m.box((X1 - 0.07, py - 0.12, F), (X1, py + 0.12, H), MAHOG_T, (215, 195, 180))
m.box((-4.55, Y0, F), (-4.31, Y0 + 0.07, H), MAHOG_T, (215, 195, 180))

# Worn red-and-gold lobby carpets (proud of marble at +0.008 m)
flat(-5.05, 0.90, -2.15, 7.05, F + 0.008, True, CARPET_T, 1.0, fit=True)     # grand central carpet
flat(-3.00, 7.05, -1.86, 7.65, F + 0.008, True, CARPET_T, 1.0, fit=True)     # threshold runner inside main door
flat(-7.75, 2.05, -5.85, 4.45, F + 0.008, True, CARPET_T, 1.0, fit=True)     # west seating rug
flat(-0.75, 2.05, 0.65, 4.45, F + 0.008, True, CARPET_T, 1.0, fit=True)      # east seating rug

# 4 refined dark wood columns (slimmer 0.30 m shaft, stepped plinths, brass rings & capitals!)
COL_XS = (-5.25, -1.95)
COL_YS = (1.55, 5.05)
for cx in COL_XS:
    for cy in COL_YS:
        m.box((cx - 0.23, cy - 0.23, F), (cx + 0.23, cy + 0.23, F + 0.14), MAHOG_T, (182, 162, 148), solid=True)
        m.box((cx - 0.20, cy - 0.20, F + 0.14), (cx + 0.20, cy + 0.20, F + 0.72), MAHOG_T, (212, 190, 172))
        m.box((cx - 0.215, cy - 0.215, F + 0.70), (cx + 0.215, cy + 0.215, F + 0.74), BRASS_T, (238, 224, 186))
        m.box((cx - 0.15, cy - 0.15, F + 0.74), (cx + 0.15, cy + 0.15, H - 0.42), MAHOG_T, (226, 204, 184), solid=True)
        m.box((cx - 0.20, cy - 0.20, H - 0.42), (cx + 0.20, cy + 0.20, H - 0.36), BRASS_T, (238, 224, 186))
        m.box((cx - 0.22, cy - 0.22, H - 0.36), (cx + 0.22, cy + 0.22, H - 0.24), MAHOG_T, (206, 184, 166))
        m.box((cx - 0.26, cy - 0.26, H - 0.24), (cx + 0.26, cy + 0.26, H), MAHOG_T, (192, 170, 152))

# Coffered mahogany ceiling beams linking the columns wall-to-wall
for cx in COL_XS:
    m.box((cx - 0.14, Y0, H - 0.24), (cx + 0.14, Y1, H), MAHOG_T, (198, 176, 158))
for cy in COL_YS:
    m.box((X0, cy - 0.14, H - 0.24), (X1, cy + 0.14, H), MAHOG_T, (198, 176, 158))

# Ceiling plaster medallions (roses) above the 3 chandeliers
for lx, ly, rad in ((-3.60, 3.30, 0.56), (-3.60, 6.28, 0.36), (-3.60, 0.15, 0.36)):
    m.rod((lx, ly, H - 0.045), (lx, ly, H), rad, CEIL_T, (236, 226, 202), sides=12)
    m.rod((lx, ly, H - 0.075), (lx, ly, H - 0.045), rad * 0.62, BRASS_T, (216, 198, 152), sides=10)

m.make()

# ---------------------------------------------------------------------------------------------------- storefront windows & doors
sets.glass(p)
frames = sets.Set(p, 'lobby frames', (0, 0, 0), 270, 1)
glass = sets.Set(p, 'lobby glass', (0, 0, 0), 270, 2)
fm, gm = frames.mesh, glass.mesh


def glass_quad(a, b, z0, z1, normal):
    gm.face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)],
            normal, 'a51_glass', (208, 220, 224), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])


def frame_panel(a, b, z0, z1, mid_bar_z=None):
    """Dark mahogany storefront frame with oriented kickplate, mullions, brass transom bar & clear glass."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -dy / L, dx / L  # outward normal (toward +y for east-to-west? Check winding!)
    if ny < 0:
        nx, ny = -nx, -ny
    kp = z0 + 0.36
    thick = 0.06
    # Oriented solid kickplate box (follows angled chamfer with zero triangular floor gap!)
    p0, p1 = (ax, ay), (bx, by)
    q0, q1 = (ax - nx * thick, ay - ny * thick), (bx - nx * thick, by - ny * thick)
    fm.face([(p0[0], p0[1], z0), (p1[0], p1[1], z0), (p1[0], p1[1], kp), (p0[0], p0[1], kp)], (nx, ny, 0), MAHOG_T, (210, 190, 172))
    fm.face([(q1[0], q1[1], z0), (q0[0], q0[1], z0), (q0[0], q0[1], kp), (q1[0], q1[1], kp)], (-nx, -ny, 0), MAHOG_T, (210, 190, 172))
    fm.face([(q0[0], q0[1], kp), (q1[0], q1[1], kp), (p1[0], p1[1], kp), (p0[0], p0[1], kp)], (0, 0, 1), BRASS_T, (232, 214, 172))
    # End vertical stiles (oriented rods/boxes along panel)
    for px_, py_ in ((ax + ux * 0.03, ay + uy * 0.03), (bx - ux * 0.03, by - uy * 0.03)):
        fm.box((px_ - 0.035, py_ - 0.035, z0), (px_ + 0.035, py_ + 0.035, z1), MAHOG_T, (212, 190, 172))
    # Oriented brass transom bar & top rail
    if mid_bar_z is not None:
        fm.rod((ax, ay, mid_bar_z), (bx, by, mid_bar_z), 0.024, BRASS_T, (226, 208, 166), sides=6)
    fm.rod((ax, ay, z1 - 0.03), (bx, by, z1 - 0.03), 0.035, MAHOG_T, (212, 190, 172), sides=6)
    # Clear glass pane (facing both ways cleanly)
    glass_quad(a, b, kp, z1 - 0.05, (nx, ny, 0))
    glass_quad(b, a, kp, z1 - 0.05, (-nx, -ny, 0))


# West storefront bay exact outer contour:
frame_panel((-5.37, 8.70), (-3.94, 8.70), BAY_Z0, BAY_Z1, mid_bar_z=F + 2.12)
frame_panel((-3.94, 8.70), (-3.03, 7.68), BAY_Z0, BAY_Z1, mid_bar_z=F + 2.12)
frame_panel((-1.83, 7.68), (-0.98, 8.70), BAY_Z0, BAY_Z1, mid_bar_z=F + 2.12)
frame_panel((-0.98, 8.70), (0.47, 8.70), BAY_Z0, BAY_Z1, mid_bar_z=F + 2.12)

# Solid collision for the 4 storefront window panels (keeping doorway clear!)
gm.solid((-5.37, 8.66, BAY_Z0), (-3.94, 8.74, BAY_Z1))
gm.solid((-0.98, 8.66, BAY_Z0), (0.47, 8.74, BAY_Z1))
for t in (0.15, 0.40, 0.65, 0.88):
    px, py = -3.94 + (-3.03 - (-3.94)) * t, 8.70 + (7.68 - 8.70) * t
    gm.solid((px - 0.14, py - 0.14, BAY_Z0), (px + 0.14, py + 0.14, BAY_Z1))
    qx, qy = -1.83 + (-0.98 - (-1.83)) * t, 7.68 + (8.70 - 7.68) * t
    gm.solid((qx - 0.14, qy - 0.14, BAY_Z0), (qx + 0.14, qy + 0.14, BAY_Z1))

# Main recessed entrance jamb fillers (leaf overlaps solid jambs by 4 cm on left/right/top!)
fm.box((DOOR_M_X0 - 0.02, DOOR_M_Y - 0.07, F), (MAIN_HINGE_X + 0.04, DOOR_M_Y + 0.07, BAY_Z1), MAHOG_T, (206, 184, 166), solid=True)
fm.box((MAIN_END_X - 0.04, DOOR_M_Y - 0.07, F), (DOOR_M_X1 + 0.02, DOOR_M_Y + 0.07, BAY_Z1), MAHOG_T, (206, 184, 166), solid=True)
fm.box((MAIN_HINGE_X, DOOR_M_Y - 0.07, DOOR_M_H - 0.04), (MAIN_END_X, DOOR_M_Y + 0.07, DOOR_M_H + 0.06), MAHOG_T, (206, 184, 166), solid=True)
glass_quad((MAIN_HINGE_X, DOOR_M_Y), (MAIN_END_X, DOOR_M_Y), DOOR_M_H + 0.06, BAY_Z1 - 0.02, (0, 1, 0))
glass_quad((MAIN_END_X, DOOR_M_Y), (MAIN_HINGE_X, DOOR_M_Y), DOOR_M_H + 0.06, BAY_Z1 - 0.02, (0, -1, 0))

# Far-west night-entry door jamb fillers & deep mahogany reveal (flush to 8.724, 3 mm behind stucco -> zero slits!)
fm.box((DOOR_W_X0 - 0.06, DOOR_W_Y - 0.06, F), (SIDE_HINGE_X + 0.04, 8.724, DOOR_W_Z1 + 0.02), MAHOG_T, (206, 184, 166), solid=True)
fm.box((SIDE_END_X - 0.04, DOOR_W_Y - 0.06, F), (DOOR_W_X1 + 0.06, 8.724, DOOR_W_Z1 + 0.02), MAHOG_T, (206, 184, 166), solid=True)
fm.box((SIDE_HINGE_X, DOOR_W_Y - 0.06, SIDE_H - 0.04), (SIDE_END_X, 8.724, DOOR_W_Z1 + 0.02), MAHOG_T, (206, 184, 166), solid=True)
# Far-west transom glass & full mahogany surround (-1.25..-0.74) sealing left/right cut edges!
glass_quad((DOOR_W_X0 + 0.04, DOOR_W_Y + 0.04), (DOOR_W_X1 - 0.04, DOOR_W_Y + 0.04), -1.21, -0.78, (0, 1, 0))
glass_quad((DOOR_W_X1 - 0.04, DOOR_W_Y + 0.04), (DOOR_W_X0 + 0.04, DOOR_W_Y + 0.04), -1.21, -0.78, (0, -1, 0))
fm.box((DOOR_W_X0 - 0.06, DOOR_W_Y - 0.03, -1.25), (DOOR_W_X0 + 0.05, 8.724, -0.74), MAHOG_T, (206, 184, 166), solid=True)
fm.box((DOOR_W_X1 - 0.05, DOOR_W_Y - 0.03, -1.25), (DOOR_W_X1 + 0.06, 8.724, -0.74), MAHOG_T, (206, 184, 166), solid=True)
fm.box((DOOR_W_X0 - 0.06, DOOR_W_Y - 0.03, -1.25), (DOOR_W_X1 + 0.06, 8.724, -1.19), MAHOG_T, (206, 184, 166))
fm.box((DOOR_W_X0 - 0.06, DOOR_W_Y - 0.03, -0.80), (DOOR_W_X1 + 0.06, 8.724, -0.74), MAHOG_T, (206, 184, 166))

fm.make()
gm.make(glass=True)

# Real swinging doors (open freely both ways!)
main_door = p.door('portal', (MAIN_HINGE_X, DOOR_M_Y, F), 0)
side_door = p.door('panel_low', (SIDE_HINGE_X, DOOR_W_Y, F), 0)


# Exterior signs facing +y (north) cleanly OUTSIDE the building face (y_front = 8.76, zero z-fighting, NOT mirrored!)
def ext_sign(tex, center_x, y_front, z_low, width, height):
    hw = width / 2
    y0, y1 = y_front, y_front + 0.04
    # Front face (+y) ordered for viewer looking south (-y): left = +x (u=0), right = -x (u=1)
    sv = np.array([
        [center_x + hw, y1, z_low], [center_x - hw, y1, z_low],
        [center_x - hw, y1, z_low + height], [center_x + hw, y1, z_low + height],
        [center_x + hw, y0, z_low], [center_x - hw, y0, z_low],
        [center_x - hw, y0, z_low + height], [center_x + hw, y0, z_low + height],
    ], float)
    # CCW facing +y: (0->1->2) cross = (-x) x (+z) = +y!
    st = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6],
                   [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2],
                   [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
    sm_i = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
    suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
    sn = np.array([[0, 1, 0]] * 4 + [[0, -1, 0]] * 4, float)
    sd = np.full((8, 4), 255, np.uint8)
    smats = [
        dff.material(tex, (255, 255, 255, 255), (1.0, 0.0, 1.0)),
        dff.material(BRASS_T, (206, 174, 108, 255), (1.0, 0.0, 1.0)),
    ]
    p.wall_sign([dff.Part(sv, st, sm_i, smats, suv, sn, sd, sd)], (0, 0, 0))


ext_sign('oh_ext_sign', -2.45, 8.75, -0.60, 3.30, 0.72)
ext_sign('oh_night', DOOR_W_C, 8.75, -0.58, 0.90, 0.36)

# ---------------------------------------------------------------------------------------------------- cut holbuild04_law
vis_holes = [
    ((-5.38, 7.66, -3.73), (0.48, 8.75, -0.75)),
    ((DOOR_W_X0 - 0.01, 8.43, -3.74), (DOOR_W_X1 + 0.01, 8.75, -1.65)),
    ((DOOR_W_X0 - 0.01, 8.43, -1.24), (DOOR_W_X1 + 0.01, 8.75, -0.75)),
]
ROOM_BOX = ((X0 - 0.02, Y0 - 0.02, -3.72), (X1 + 0.02, Y1 + 0.02, H + 0.02))
parts = []
for q in B.parts:
    q = cut.part(q, *ROOM_BOX, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

solid = cut.collision(B.collision, *ROOM_BOX, **p.in_building(B))
for low, high in vis_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building
p.map_lines.append('NoOccluder=1037.78, -1167.07, 31.1916')

# ---------------------------------------------------------------------------------------------------- 1. reception desk & pigeonholes
# South-east wall: x = -3.95..-0.55, back wall y = Y0 (-1.60), clerk stands at y = -0.95, desk front at y = 0.05 (facing +y north!)
# Remember sets.Set(facing=90): local -y is NORTH (+y in building), local +y is SOUTH (-y in building), local +x is WEST!
rd = sets.Set(p, 'reception desk', (-2.25, Y0, F), 90, 10)
rm = rd.mesh
rm.box((-1.70, -1.65, 0.0), (1.70, -0.95, 0.94), MAHOG_T, (218, 196, 178))
rm.box((-1.71, -1.665, 0.0), (1.71, -1.645, 0.12), BRASS_T, (238, 224, 186))
for px in (-1.28, -0.44, 0.44, 1.28):
    rm.box((px - 0.34, -1.67, 0.20), (px + 0.34, -1.645, 0.84), MAHOG_T, (182, 158, 140))
    rm.box((px - 0.28, -1.678, 0.26), (px + 0.28, -1.668, 0.78), BRASS_T, (214, 192, 148))
# Green-veined marble countertop (0.99 m high)
rm.box((-1.76, -1.72, 0.94), (1.76, -0.90, 0.99), GMARBLE_T, (240, 240, 236))
# Brass service rail along west half of front edge
for rx in (-1.55, -0.45):
    rm.rod((rx, -1.66, 0.99), (rx, -1.66, 1.18), 0.016, BRASS_T, (240, 224, 180), sides=8)
rm.rod((-1.58, -1.66, 1.18), (-0.42, -1.66, 1.18), 0.016, BRASS_T, (240, 224, 180), sides=8)
# Brass RECEPTION desk sign plaque facing north
rm.box((0.40, -1.64, 0.99), (0.86, -1.56, 1.11), MAHOG_T, (255, 255, 255),
       faces={'y': dict(texture=RECEP_T, colour=(255, 255, 255), fit=True)})
# Brass service bell
rm.rod((0.18, -1.52, 0.99), (0.18, -1.52, 1.005), 0.058, IRON_T, (100, 96, 92), sides=10)
rm.rod((0.18, -1.52, 1.005), (0.18, -1.52, 1.055), 0.052, BRASS_T, (248, 232, 180), sides=10, end_radius=0.018)
rm.rod((0.18, -1.52, 1.055), (0.18, -1.52, 1.072), 0.014, BRASS_T, (250, 236, 188), sides=8)
# Open guest register ledger
rm.box((-0.44, -1.48, 0.99), (0.04, -1.16, 1.015), LEDGER_T, (255, 255, 255), fit=True)
# Antique brass cash box (east end, avoids modern till 2369)
rm.box((0.92, -1.32, 0.99), (1.32, -1.04, 1.13), BRASS_T, (226, 206, 162))
rm.box((0.91, -1.33, 1.08), (1.33, -1.03, 1.14), MAHOG_T, (172, 148, 128))
# Green banker's desk lamp
rm.rod((-1.22, -1.24, 0.99), (-1.22, -1.24, 1.02), 0.075, BRASS_T, (240, 224, 178), sides=10)
rm.rod((-1.22, -1.24, 1.02), (-1.22, -1.24, 1.30), 0.015, BRASS_T, (240, 224, 178), sides=8)
rm.box((-1.36, -1.34, 1.26), (-1.08, -1.14, 1.33), GMARBLE_T, (140, 240, 150))

# Pigeonhole Mail & Key Rack — backboard AT SOUTH WALL (y = -0.05..-0.01), OPEN toward north (-y = -0.28)!
PW, PZ0, PZ1 = 1.45, 0.96, 2.38
rm.box((-PW, -0.30, PZ0 - 0.06), (PW, -0.01, PZ0), MAHOG_T, (206, 184, 166))   # base ledge
rm.box((-PW, -0.05, PZ0), (PW, -0.01, PZ1), MAHOG_T, (108, 86, 72))           # dark recessed backboard!
rm.box((-PW - 0.05, -0.32, PZ1), (PW + 0.05, -0.01, PZ1 + 0.10), MAHOG_T, (216, 194, 176))  # crown cornice
cols, rows = 6, 5
cw, rh = (PW * 2) / cols, (PZ1 - PZ0) / rows
for c in range(cols + 1):
    cx = -PW + c * cw
    rm.box((cx - 0.018, -0.28, PZ0), (cx + 0.018, -0.05, PZ1), MAHOG_T, (226, 204, 184))
for r in range(rows + 1):
    rz = PZ0 + r * rh
    rm.box((-PW, -0.28, rz - 0.018), (PW, -0.05, rz + 0.018), MAHOG_T, (226, 204, 184))
# Brass key hooks, gleaming brass tags, and yellowed letters clearly visible inside the 30 open cubbies!
rng_k = np.random.RandomState(202)
for r in range(rows):
    for c in range(cols):
        cx = -PW + (c + 0.5) * cw
        rz = PZ0 + r * rh
        if (r + c * 3) % 4 != 0:
            rm.box((cx - 0.03, -0.14, rz + rh * 0.62), (cx + 0.03, -0.11, rz + rh * 0.72), BRASS_T, (244, 228, 176))
            rm.rod((cx, -0.12, rz + rh * 0.36), (cx, -0.12, rz + rh * 0.62), 0.010, BRASS_T, (248, 232, 178), sides=5)
        if rng_k.random() < 0.48:
            off = rng_k.uniform(-0.06, 0.06)
            env_col = (238, 226, 194) if (r + c) % 2 else (222, 208, 174)
            rm.box((cx - 0.09 + off, -0.24, rz + 0.025), (cx + 0.09 + off, -0.14, rz + 0.13),
                   CEIL_T, env_col)

# Framed brass Wall Clock & Rates Plaque above pigeonholes
rm.box((-0.34, -0.07, 2.58), (0.34, -0.01, 3.26), BRASS_T, (255, 255, 255),
       faces={'y': dict(texture=CLOCK_T, colour=(255, 255, 255), fit=True)})
rm.box((-1.52, -0.06, 2.56), (-0.72, -0.01, 3.16), MAHOG_T, (255, 255, 255),
       faces={'y': dict(texture=RATES_T, colour=(255, 255, 255), fit=True)})
rm.solid((-1.76, -1.72, 0.0), (1.76, -0.90, 1.15))
rm.solid((-PW, -0.30, PZ0 - 0.06), (PW, 0.0, PZ1 + 0.10))
rd.occupies((-1.76, -1.72, 0.0), (1.76, -0.90, 1.35))
rm.make()
sets.telephone(p, (-1.62, -0.34, F + 0.99), 90, colour=(42, 38, 36), seed=12)

# ---------------------------------------------------------------------------------------------------- 2. dead lift with folding gate
el = sets.Set(p, 'dead elevator', (-6.35, Y0, F), 90, 20)
em = el.mesh
em.box((-0.82, -0.22, 0.0), (0.82, -0.01, 2.48), IRON_T, (38, 36, 36))
for cx in (-0.34, -0.26, 0.24):
    em.rod((cx, -0.08, 0.0), (cx, -0.08, 2.48), 0.011, IRON_T, (112, 106, 98), sides=5)
em.box((-1.08, -0.32, 0.0), (-0.82, -0.01, 2.74), MAHOG_T, (214, 192, 174))
em.box((0.82, -0.32, 0.0), (1.08, -0.01, 2.74), MAHOG_T, (214, 192, 174))
em.box((-1.14, -0.36, 2.48), (1.14, -0.01, 2.78), MAHOG_T, (214, 192, 174))
em.box((-0.85, -0.33, 0.0), (-0.80, -0.28, 2.48), BRASS_T, (238, 224, 182))
em.box((0.80, -0.33, 0.0), (0.85, -0.28, 2.48), BRASS_T, (238, 224, 182))
em.box((-0.86, -0.34, 2.44), (0.86, -0.28, 2.50), BRASS_T, (238, 224, 182))
em.box((-0.44, -0.30, 2.78), (0.44, -0.18, 3.22), BRASS_T, (255, 255, 255),
       faces={'y': dict(texture=DIAL_T, colour=(255, 255, 255), fit=True)})
em.box((-0.88, -0.44, 0.0), (0.88, -0.04, 0.025), BRASS_T, (206, 186, 144))
em.box((0.89, -0.35, 1.08), (1.01, -0.32, 1.32), BRASS_T, (238, 224, 180))
for bz in (1.15, 1.25):
    em.rod((0.95, -0.37, bz), (0.95, -0.34, bz), 0.020, IRON_T, (60, 58, 56), sides=8)
# Wrought-iron FOLDING SCISSOR GATE (ajar on right showing dark dead shaft!)
gate_xs = [-0.80, -0.66, -0.52, -0.36, -0.18, 0.02, 0.24, 0.48]
for gx in gate_xs:
    em.box((gx - 0.014, -0.26, 0.025), (gx + 0.014, -0.23, 2.44), IRON_T, (134, 130, 126))
for gx0, gx1 in zip(gate_xs, gate_xs[1:]):
    for gz0, gz1 in ((0.18, 0.72), (0.72, 1.26), (1.26, 1.80), (1.80, 2.34)):
        em.rod((gx0, -0.245, gz0), (gx1, -0.245, gz1), 0.010, IRON_T, (142, 138, 134), sides=4)
        em.rod((gx0, -0.245, gz1), (gx1, -0.245, gz0), 0.010, IRON_T, (142, 138, 134), sides=4)
em.box((-0.82, -0.27, 2.38), (0.82, -0.22, 2.44), IRON_T, (108, 104, 102))
em.box((-0.34, -0.30, 1.32), (0.28, -0.27, 1.63), OUTORDER_T, (255, 255, 255),
       faces={'y': dict(texture=OUTORDER_T, colour=(255, 255, 255), fit=True)})
em.solid((-1.08, -0.36, 0.0), (1.08, 0.0, 2.75))
el.occupies((-1.08, -0.36, 0.0), (1.08, 0.0, 3.22))
em.make()

# Closed mahogany STAIRS door on the west wall south of the lounge
st = sets.Set(p, 'stairs door', (X0, 0.15, F), 0, 25)
sm_ = st.mesh
sm_.box((-0.56, -0.06, 0.0), (0.56, -0.01, 2.18), MAHOG_T, (206, 184, 166))
sm_.box((-0.47, -0.09, 0.0), (0.47, -0.06, 2.08), MAHOG_T, (176, 154, 138))
for pz0, pz1 in ((0.18, 0.88), (1.04, 1.90)):
    sm_.box((-0.36, -0.105, pz0), (0.36, -0.085, pz1), MAHOG_T, (152, 130, 114))
sm_.rod((0.36, -0.14, 0.98), (0.36, -0.08, 0.98), 0.028, BRASS_T, (244, 228, 178), sides=8)
sm_.box((-0.32, -0.11, 2.26), (0.32, -0.02, 2.50), MAHOG_T, (255, 255, 255),
        faces={'y': dict(texture=STAIRS_T, colour=(255, 255, 255), fit=True)})
st.occupies((-0.56, -0.12, 0.0), (0.56, 0.0, 2.50))
sm_.make()

# ---------------------------------------------------------------------------------------------------- 3. vintage cigarette machine
cm = sets.Set(p, 'cigarette machine', (X0, 5.95, F), 0, 30)
cmm = cm.mesh
cmm.box((-0.47, -0.44, 0.0), (0.47, -0.02, 0.14), IRON_T, (84, 80, 76))
cmm.box((-0.47, -0.44, 0.14), (0.47, -0.02, 1.56), BRASS_T, (156, 48, 46))
cmm.box((-0.43, -0.455, 0.78), (0.43, -0.435, 1.48), CIG_T, (255, 255, 255),
        faces={'y': dict(texture=CIG_T, colour=(255, 255, 255), fit=True)})
cmm.box((-0.44, -0.452, 0.18), (0.44, -0.435, 0.76), CEIL_T, (226, 218, 198))
for kx in (-0.32, -0.20, -0.08, 0.04, 0.16, 0.28):
    cmm.rod((kx, -0.50, 0.62), (kx, -0.44, 0.62), 0.014, BRASS_T, (226, 228, 232), sides=8)
    cmm.rod((kx, -0.52, 0.62), (kx, -0.49, 0.62), 0.024, BRASS_T, (238, 240, 244), sides=8)
cmm.box((0.28, -0.468, 0.78), (0.40, -0.45, 0.90), IRON_T, (186, 188, 192))
cmm.box((-0.34, -0.47, 0.26), (0.34, -0.43, 0.44), IRON_T, (52, 50, 48))
cmm.box((-0.36, -0.48, 0.24), (0.36, -0.43, 0.28), BRASS_T, (216, 218, 222))
cmm.solid((-0.48, -0.48, 0.0), (0.48, 0.0, 1.56))
cm.occupies((-0.48, -0.50, 0.0), (0.48, 0.0, 1.58))
cmm.make()

# ---------------------------------------------------------------------------------------------------- 4. dusty chandeliers & wall sconces
ch = sets.Set(p, 'chandeliers', (0, 0, 0), 270, 40)
chm = ch.mesh


def add_chandelier(cx, cy, radius=0.68, arms=6, tiers=2, drop=1.18):
    top = H - 0.06
    bot = top - drop
    chm.rod((cx, cy, bot + 0.12), (cx, cy, top), 0.018, BRASS_T, (216, 198, 152), sides=4)
    chm.rod((cx, cy, bot + 0.08), (cx, cy, bot + 0.46), 0.078, BRASS_T, (226, 206, 154), sides=6, end_radius=0.042)
    chm.rod((cx, cy, bot), (cx, cy, bot + 0.10), 0.048, BRASS_T, (212, 192, 146), sides=6, end_radius=0.022)
    for t in range(tiers):
        tr = radius * (1.0 if t == 0 else 0.62)
        tz = bot + (0.28 if t == 0 else 0.62)
        na = arms if t == 0 else max(4, arms // 2)
        for i in range(na):
            a0 = 2 * math.pi * i / na
            a1 = 2 * math.pi * (i + 1) / na
            p0 = (cx + math.cos(a0) * tr, cy + math.sin(a0) * tr, tz)
            p1 = (cx + math.cos(a1) * tr, cy + math.sin(a1) * tr, tz)
            chm.rod((cx, cy, tz - 0.06), p0, 0.012, BRASS_T, (220, 202, 154), sides=4)
            chm.rod(p0, p1, 0.008, BRASS_T, (196, 186, 162), sides=3)
            chm.rod((p0[0], p0[1], tz), (p0[0], p0[1], tz + 0.10), 0.020, CEIL_T, (236, 224, 192), sides=5)
            chm.rod((p0[0], p0[1], tz + 0.10), (p0[0], p0[1], tz + 0.17), 0.028, CEIL_T, (255, 226, 162), sides=5)
            chm.rod((p0[0], p0[1], tz - 0.09), (p0[0], p0[1], tz - 0.01), 0.016, CEIL_T, (226, 224, 212), sides=4)


add_chandelier(-3.60, 3.30, radius=0.72, arms=8, tiers=2, drop=1.22)
add_chandelier(-3.60, 6.28, radius=0.44, arms=5, tiers=1, drop=0.92)
add_chandelier(-3.60, 0.15, radius=0.44, arms=5, tiers=1, drop=0.92)

# Brass shaded wall sconces placed clear of the framed pictures!
for sx, sy, nx, ny in (
    (X0 + 0.02, 4.60, 1, 0),
    (X0 + 0.02, 1.95, 1, 0),
    (X1 - 0.02, 4.60, -1, 0),
    (X1 - 0.02, 1.95, -1, 0),
    (-4.43, Y0 + 0.02, 0, 1),
):
    chm.box((sx - 0.06, sy - 0.06, F + 2.02), (sx + 0.06, sy + 0.06, F + 2.22), BRASS_T, (228, 206, 156))
    bx, by = sx + nx * 0.16, sy + ny * 0.16
    chm.rod((sx, sy, F + 2.12), (bx, by, F + 2.12), 0.015, BRASS_T, (228, 206, 156), sides=6)
    chm.rod((bx, by, F + 2.14), (bx, by, F + 2.30), 0.075, CEIL_T, (255, 224, 158), sides=8, end_radius=0.048)
chm.make()

# ---------------------------------------------------------------------------------------------------- 5. tall potted parlor palms
pm_set = sets.Set(p, 'parlor palms', (0, 0, 0), 270, 50)
pmm = pm_set.mesh


def add_palm(px, py, scale=1.0, seed=0):
    """Lush twenties parlor palm in brass-banded green marble urn: closed broad tapered 3D leaf-fan prisms (watertight, low-poly!)."""
    rp = np.random.RandomState(seed)
    r0 = 0.22 * scale
    pmm.rod((px, py, F), (px, py, F + 0.08 * scale), r0 * 0.92, MAHOG_T, (176, 154, 136), sides=8)
    pmm.rod((px, py, F + 0.08 * scale), (px, py, F + 0.54 * scale), r0 * 0.72, GMARBLE_T, (112, 136, 118), sides=8, end_radius=r0)
    pmm.rod((px, py, F + 0.51 * scale), (px, py, F + 0.56 * scale), r0 * 1.04, BRASS_T, (238, 220, 172), sides=8)
    pmm.rod((px, py, F + 0.24 * scale), (px, py, F + 0.28 * scale), r0 * 0.85, BRASS_T, (238, 220, 172), sides=8)
    pmm.rod((px, py, F + 0.53 * scale), (px, py, F + 0.55 * scale), r0 * 0.92, IRON_T, (64, 52, 42), sides=8)
    crown_z = F + 1.38
    for tx, ty in ((-0.04, -0.02), (0.04, -0.02), (0.0, 0.04)):
        pmm.rod((px + tx * 0.6, py + ty * 0.6, F + 0.54 * scale), (px + tx, py + ty, crown_z),
                0.022 * scale, MAHOG_T, (112, 98, 72), sides=4, end_radius=0.016 * scale)

    def blade(p0, p1, w, col, thick=0.010):
        """Closed flat diamond-prism palm blade (12 tris? No, 8 tris closed wedge — 100% watertight, lush flat leaf!)."""
        a, b = np.asarray(p0, float), np.asarray(p1, float)
        d = b - a
        L = np.linalg.norm(d)
        if L < 1e-4:
            return
        u = d / L
        side = np.cross(u, (0, 0, 1))
        sl = np.linalg.norm(side)
        side = side / sl if sl > 1e-4 else np.array([1.0, 0, 0])
        up = np.cross(side, u)
        mid = a + d * 0.44
        ring = [mid + side * w, mid + up * thick, mid - side * w, mid - up * thick]
        pts = [a, b, *ring]
        # Build closed 8-tri bipyramid using pmm.face with outward normals
        for i in range(4):
            j = (i + 1) % 4
            for apex, tri in ((a, (a, ring[j], ring[i])), (b, (b, ring[i], ring[j]))):
                n = np.cross(tri[1] - tri[0], tri[2] - tri[0])
                nl = np.linalg.norm(n)
                if nl > 1e-6:
                    pmm.face(tri, n / nl, CEIL_T, col)

    # 8 lush arching parlor-palm fronds (outer drooping tier + inner rising tier, zero bare antler rods!)
    for i in range(8):
        ang = (2 * math.pi * i / 8) + rp.uniform(-0.10, 0.10)
        elev = 0.24 + (i % 2) * 0.16
        flen = (0.58 + (i % 2) * 0.10) * scale
        ux, uy = math.cos(ang), math.sin(ang)
        sx_, sy_ = -uy, ux
        col = (60, 96, 48) if i % 2 else (44, 74, 38)
        col_hi = (74, 112, 56) if i % 2 else (54, 86, 44)
        base = (px + ux * 0.03, py + uy * 0.03, crown_z - 0.03)
        tip = (px + ux * flen * 1.02, py + uy * flen * 1.02, crown_z + flen * (0.06 + elev * 0.35))
        blade(base, tip, 0.092 * scale, col)
        for side in (-1, 1):
            tip_s = (tip[0] + sx_ * side * 0.21 * scale - ux * 0.12 * scale,
                     tip[1] + sy_ * side * 0.21 * scale - uy * 0.12 * scale,
                     tip[2] - 0.02 * scale)
            blade((base[0] + sx_ * side * 0.02, base[1] + sy_ * side * 0.02, base[2] + 0.03), tip_s, 0.078 * scale, col_hi)
    # Inner rising crown of 4 younger green palm fronds filling the center naturally
    for i in range(4):
        ang = (2 * math.pi * i / 4) + 0.38
        ux, uy = math.cos(ang), math.sin(ang)
        base = (px + ux * 0.02, py + uy * 0.02, crown_z)
        tip = (px + ux * 0.34 * scale, py + uy * 0.34 * scale, crown_z + 0.42 * scale)
        blade(base, tip, 0.080 * scale, (70, 108, 52))
    pmm.solid((px - r0, py - r0, F), (px + r0, py + r0, F + 0.72 * scale))


add_palm(-4.65, 7.90, scale=0.86, seed=51)   # west bay window palm (fronds stay cleanly inside y=8.70 glass!)
add_palm(-0.25, 7.90, scale=0.86, seed=52)   # east bay window palm (fronds stay cleanly inside y=8.70 glass!)
add_palm(-4.58, -1.02, scale=1.08, seed=53)  # beside dead lift / reception desk
add_palm(0.45, -1.20, scale=0.98, seed=54)   # south-east corner palm (leaves clean 1.1m walk behind desk!)
pmm.make()

# ---------------------------------------------------------------------------------------------------- 6. coffee tables, luggage, payphone & newspapers
dt = sets.Set(p, 'lobby details', (0, 0, 0), 270, 60)
dtm = dt.mesh


def brass_side_table(tx, ty, r=0.40, h=0.52):
    dtm.rod((tx, ty, F), (tx, ty, F + 0.04), 0.24, BRASS_T, (212, 192, 146), sides=8)
    dtm.rod((tx, ty, F + 0.04), (tx, ty, F + h - 0.04), 0.032, MAHOG_T, (186, 162, 144), sides=8)
    dtm.rod((tx, ty, F + h - 0.04), (tx, ty, F + h), r, GMARBLE_T, (226, 224, 216), sides=12)
    dtm.rod((tx, ty, F + h - 0.045), (tx, ty, F + h - 0.015), r + 0.015, BRASS_T, (238, 220, 172), sides=12)
    dtm.solid((tx - r, ty - r, F), (tx + r, ty + r, F + h))


brass_side_table(-7.05, 3.25, r=0.42, h=0.50)
dtm.face([(-7.26, 3.06, F + 0.508), (-6.88, 3.12, F + 0.508), (-6.92, 3.44, F + 0.508), (-7.30, 3.38, F + 0.508)],
         (0, 0, 1), NEWS_T, (255, 255, 255), fit=True)

brass_side_table(0.08, 3.25, r=0.38, h=0.50)
dtm.face([(-0.10, 3.08, F + 0.508), (0.24, 3.10, F + 0.508), (0.22, 3.42, F + 0.508), (-0.12, 3.40, F + 0.508)],
         (0, 0, 1), NEWS_T, (255, 255, 255), fit=True)

# Vintage battered leather steamer trunk & suitcase parked cleanly beside the east wall north of armchairs
dtm.box((0.18, 5.20, F), (0.78, 5.76, F + 0.42), MAHOG_T, (132, 92, 68), solid=True)
dtm.box((0.17, 5.28, F), (0.79, 5.32, F + 0.43), BRASS_T, (206, 182, 132))
dtm.box((0.17, 5.64, F), (0.79, 5.68, F + 0.43), BRASS_T, (206, 182, 132))
dtm.box((0.26, 5.32, F + 0.42), (0.70, 5.66, F + 0.58), MAHOG_T, (168, 108, 72))
dtm.rod((0.48, 5.46, F + 0.58), (0.54, 5.46, F + 0.63), 0.015, BRASS_T, (226, 206, 152), sides=5)

# Vintage wall payphone on the east wall (y = 6.18)
dtm.box((X1 - 0.18, 6.00, F + 1.18), (X1, 6.36, F + 1.66), IRON_T, (255, 255, 255),
        faces={'x': dict(texture=PAYPHONE_T, colour=(255, 255, 255), fit=True)})
dtm.box((X1 - 0.28, 5.94, F + 0.86), (X1, 6.42, F + 0.92), MAHOG_T, (206, 184, 164))
dtm.rod((X1 - 0.22, 6.06, F + 1.24), (X1 - 0.22, 6.06, F + 1.54), 0.022, IRON_T, (40, 38, 36), sides=6)

dtm.make()
sets.cup(p, (-6.82, 3.04, F + 0.50), 220, (238, 230, 212), mug=True, seed=61)
sets.cup(p, (0.20, 3.36, F + 0.50), 160, (226, 218, 198), mug=True, seed=62)

# Framed pictures from the actual game world (no sconces crossing them!)
sets.picture(p, (X1, 3.25, F), 180, image=pictures.photo(local(0.0, 24.0, 1.5), local(-2.4, 8.7, 3.2), (512, 384)),
             width=1.40, height=0.96, z=2.05, mount=0.04, frame=(78, 44, 28))
sets.picture(p, (X0, 3.25, F), 0, image=pictures.state_map((600, -1600), (1400, -800), (512, 384)),
             width=1.30, height=0.92, z=2.05, mount=0.04, frame=(78, 44, 28))

# ---------------------------------------------------------------------------------------------------- 7. game furniture props
def prop(number, x, y, facing, z=F, collide=True):
    s = sets.Set(p, 'prop %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


prop(1735, -7.05, 4.45, 270)   # faded floral wingback facing south across west coffee table
prop(1711, -7.05, 2.05, 90)    # worn ochre club armchair facing north
prop(1705, 0.08, 4.45, 270)    # faded brown leather club armchair facing south
prop(1705, 0.08, 2.05, 90)     # faded brown leather club armchair facing north

prop(1549, -7.65, 5.15, 0)     # standing brass/iron ashtray beside cigarette machine
prop(1549, -0.18, -0.15, 180)  # standing ashtray beside reception desk

# Cast-iron dusty steam radiator cleanly on the floor against east wall (s.game auto-seats z=F!)
prop(1738, 0.65, 7.05, 180, z=F)

# Vintage brass-look standard lamps flanking the lobby bays (east lamp shifted west of radiator!)
sets.standard_lamp(p, (-5.10, 7.82, F), 0, style='shade', colour=(236, 206, 148), seed=71)
sets.standard_lamp(p, (-0.72, 7.82, F), 180, style='shade', colour=(236, 206, 148), seed=72)

# ---------------------------------------------------------------------------------------------------- 8. people (desk clerk + 2 permanent guests + visitors)
CLERK = (-2.25, -0.98)
PAY = (-2.25, 0.62)
NODES = [
    (-2.43, 9.60),   # 1 outside main recessed door (sidewalk)
    (-2.43, 6.55),   # 2 inside main door on carpet runner
    (-3.60, 4.20),   # 3 central nave middle
    (-3.60, 1.55),   # 4 front of reception / elevator junction
    (-2.25, 0.62),   # 5 desk checkout spot
    (-6.15, 5.95),   # 6 cigarette machine area
    (-6.35, -0.45),  # 7 looking at dead elevator
    (-0.75, 6.10),   # 8 payphone / east window bay
    (-6.87, 7.30),   # 9 inside far-west night entry door
    (-3.60, 6.35),   # 10 front nave north of west column (clear link to 6!)
]
LINKS = '1-2,2-3,3-4,4-5,4-7,2-8,2-10,10-6,6-9'
EXITS = [(-18.5, 10.6), (16.5, 10.6)]
SPOTS = [(5, 180), (6, 90), (7, 180), (8, 270)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, 8.70, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.OldHotelLS]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.OldHotelLS]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=25,55
Clerk=147, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=5, %.0f
''' % (box, ANGLE % 360, node(-3.60, 3.20), *local(*CLERK, F + 1.0), turn(0),
       node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(180))

# Two permanent long-stay hotel guests with DISTINCT sitting/reading animations
CROWD = [
    (158, (-7.05, 4.45 - 0.44), 180, 'PED, SEAT_idle'),            # man seated in floral wingback
    (197, (0.08, 2.05 + 0.44), 0, 'INT_OFFICE, OFF_Sit_Read'),     # older woman seated reading newspaper
]
p.ini += '\n[Crowd.OldHotelLS]\nRadius=45\nCenter=%s\n' % node(-3.60, 3.20) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(-2.43, 10.6, F + 0.4)
# Door openings: 4 cm narrower left/right/top than leaf so doors overlap frame properly; reach cleanly to outer face!
p.opening((MAIN_HINGE_X + 0.04, DOOR_M_Y - 0.07, F), (MAIN_END_X - 0.04, 7.76, DOOR_M_H - 0.04), axis=1)
p.opening((SIDE_HINGE_X + 0.04, DOOR_W_Y - 0.07, F), (SIDE_END_X - 0.04, 8.74, SIDE_H - 0.04), axis=1)
# Transoms & single full-width storefront bay opening (covers angled chamfers without artificial axis=0 camera angles!)
p.opening((DOOR_W_X0 - 0.01, 8.40, -1.24), (DOOR_W_X1 + 0.01, 8.74, -0.75), axis=1)
p.opening((DOOR_M_X0, 7.60, DOOR_M_H), (DOOR_M_X1, 7.76, -0.75), axis=1)
p.opening((-5.38, 8.64, BAY_Z0), (0.48, 8.75, -0.75), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'main door inside': (-2.43, 6.55),
    'side door inside': (-6.87, 7.25),
    'side door outside': (-6.87, 9.80),
    'reception desk': PAY,
    'behind desk': CLERK,
    'dead elevator': (-6.35, -0.55),
    'cigarette machine': (-6.75, 5.95),
    'west lounge': (-5.95, 3.25),
    'east lounge': (-1.15, 3.25),
    'payphone': (-0.45, 6.10),
    'stairs door': (-6.85, 0.15),
}.items()}

EYES = [local(*q) for q in (
    (-2.43, 6.55, F + 1.65), (-6.87, 7.25, F + 1.65), (-3.60, 3.25, F + 1.65),
    (-3.60, 0.85, F + 1.65), (-6.15, 3.25, F + 1.65), (-1.15, 3.25, F + 1.65),
    (-6.35, -0.45, F + 1.65), (-2.25, 0.65, F + 1.65), (-6.75, 5.95, F + 1.65),
    (-0.60, 5.90, F + 1.65), (-4.60, 6.80, F + 1.65), (-0.40, 6.80, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=74, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-2.43, 21.5, F + 2.4), (-2.43, 8.6, F + 2.0), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-3.60, 3.40, 17.5), (-3.60, 3.42, F), (1280, 800), 48, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-2.55, 6.75, F + 1.72), (-3.25, -1.40, F + 1.45), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-6.50, -0.15, F + 1.68), (-1.20, 5.80, F + 1.40), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    desk = look((-4.40, 2.85, F + 1.62), (-2.20, -1.30, F + 1.35), (1280, 800), 72)
    desk.save(os.path.join(folder, 'desk.png'))
    lift = look((-4.10, 2.65, F + 1.62), (-6.35, -1.40, F + 1.40), (1280, 800), 72)
    lift.save(os.path.join(folder, 'lift.png'))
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
