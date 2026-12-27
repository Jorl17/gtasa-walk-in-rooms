"""Desert Crown Trophies & Engraving in Las Venturas: the yellow stucco commercial building `vgnlowbuild12` at (2148, 2833).

A 1992 neighborhood trophy and engraving shop built into the main front bay of vgnlowbuild12. The painted door and big
industrial street window become real, framed in dark walnut and slate steel to match the exterior. Inside, a sloped
aged-plaster ceiling with dark walnut beams rises over worn oak floorboards and a clean burgundy runner: floor-to-ceiling
walnut shelves packed with golden cups and bowling figures, a central burgundy velvet showcase island, a walnut plaque
wall lit by brass picture lamps, a small "UNCLAIMED / TYPOS" wall of wrong engravings as the shop's one dry joke, a
walnut checkout counter with a retro till (2422), an upright rack of colorful satin ribbon rolls, and a dusty back-east
engraving corner with two pantograph engraving machines, brass letter templates, shavings, and a task lamp.

Local frame of vgnlowbuild12 (rotated -90 deg in world):
  -y = street front (west in world), +y = back (east), -x = north (left facing building), +x = south (right wing).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import cut
import dff
import scene
import sets
import txd
from place import Place

p = Place('TrophiesLV', 'vgnlowbuild12', (2148, 2833), 102360, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# ---------------------------------------------------------------------------------------------------- dimensions
# Asphalt ground (vegasnedge20) is dead flat at -1.898 across the entire footprint.
GROUND = -1.898
F = -1.840                         # 5.8 cm above asphalt everywhere (meets >= 4 cm requirement)
X0, X1 = -7.84, 2.30               # 10.14 m wide (west outer wall -8.06..-7.98; inside main building before east wall 6.09)
Y0, Y1 = -2.62, 2.60               # 5.22 m deep (front outer wall -2.875 -> 25.5 cm wall depth; back wall well inside 6.34)
OUTER_FRONT = -2.875

# Exact sloped roof soffit: 1.451 at y=-2.62 down to 0.939 at y=+2.60 (slope -0.09822 m/m).
# Ceiling sits ~7 cm cleanly below the building soffit everywhere.
def ceil_z(y):
    return 1.380 - 0.0982 * (y - Y0)

C_FRONT = ceil_z(Y0)               # 1.380 (3.22 m headroom)
C_BACK = ceil_z(Y1)                # 0.867 (2.71 m headroom)

# Exact painted door (vgsclubdoor02_128) and window (ws_warehswin2) measured from vgnlowbuild12:
DOOR_RAW = (-3.625, -1.844, -1.883, 1.062)
DOOR_C = -2.735
DOOR_W, DOOR_H = 0.95, 2.10        # 'portal' slim dark-wood glass door with brass handles
DOOR_X0, DOOR_X1 = DOOR_C - DOOR_W / 2, DOOR_C + DOOR_W / 2   # -3.210 to -2.260
DOOR_TOP = F + DOOR_H              # +0.260

WIN_RAW = (-7.109, -4.805, -0.961, 0.859)
WIN_GLASS_Y = -2.72

# ---------------------------------------------------------------------------------------------------- palette & textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def noise_img(w, h, base, amp, seed, blur=0.5):
    rng = np.random.default_rng(seed)
    arr = np.asarray(base, float) + rng.normal(0, amp, (h, w, 1))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return img.filter(ImageFilter.GaussianBlur(blur)) if blur > 0 else img


def make_sign(name, size, bg, lines, border=None, face='georgiab'):
    w, h = size
    img = noise_img(w, h, bg, 4, hash(name) & 0xFFFF, blur=0.4)
    d = ImageDraw.Draw(img)
    if border:
        bw = max(4, h // 26)
        d.rectangle((bw, bw, w - 1 - bw, h - 1 - bw), outline=border, width=max(2, bw // 2))
        d.rectangle((bw * 2 + 2, bw * 2 + 2, w - 3 - bw * 2, h - 3 - bw * 2), outline=border, width=1)
    for y, text, tall, col in lines:
        s = max(10, int(tall * h))
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.86 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=col, anchor='mm')
    return p.texture(name, img)


WALNUT_COL = (92, 58, 36)
WALNUT_DARK = (58, 36, 22)
CREAM = (242, 232, 206)
BURGUNDY = (104, 24, 34)
BURGUNDY_DEEP = (68, 16, 24)
GOLD_BRIGHT = (228, 184, 62)
GOLD_DEEP = (176, 132, 34)
SILVER_COL = (206, 210, 214)
STEEL_COL = (66, 70, 74)
SLATE_FRAME = (58, 66, 70)
MACHINE_GREEN = (62, 82, 68)
INK = (34, 26, 20)
DUST_COL = (204, 186, 138)

# 1. Warm worn oak/walnut plank floor (NOT checked — avoids alike.py recipe)
rng = np.random.default_rng(101)
fl = np.zeros((256, 256, 3), dtype=float)
fl[:, :] = (138, 98, 62)
for row in range(8):
    y0, y1 = row * 32, (row + 1) * 32
    off = (row * 53) % 128
    for x0 in range(-128, 256, 128):
        xs, xe = max(0, x0 + off), min(256, x0 + off + 128)
        if xs < xe:
            shade = rng.uniform(-14, 12)
            tint = rng.uniform(-6, 6)
            fl[y0:y1, xs:xe] += [shade + tint, shade, shade - tint * 0.6]
            fl[y0:y1, xs:min(256, xs + 2)] -= 38
    fl[y0:y0 + 2, :] -= 44
# fine longitudinal grain
grain = rng.normal(0, 4.5, (256, 32, 1)).repeat(8, axis=1)
fl += grain
fl_img = Image.fromarray(np.clip(fl, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.4))
FLOOR_T = p.texture('tl_floor', fl_img, plain=True)

# 2. Vintage warm parchment-cream subtle vertical stripe wallpaper (ONE continuous material floor-to-ceiling!)
wp = np.zeros((128, 128, 3), dtype=float)
wp[:, :] = (224, 212, 186)
for x in range(0, 128, 16):
    wp[:, x:x + 7] = (212, 198, 170)
    wp[:, x + 7:x + 8] = (198, 184, 156)
wp += rng.normal(0, 3.0, (128, 128, 1))
WALL_T = p.texture('tl_wall', Image.fromarray(np.clip(wp, 0, 255).astype(np.uint8)), plain=True)

# 3. Aged ivory plaster ceiling (NOT gun_ceiling1128!)
ceil_img = noise_img(128, 128, (226, 218, 198), 4.5, 103, blur=0.8)
CEIL_T = p.texture('tl_ceil', ceil_img, plain=True)

# 4. Rich dark walnut wood grain (for shelves, plaques, counter, beams, door trim)
wl = np.zeros((128, 128, 3), dtype=float)
wl[:, :] = (108, 68, 42)
for y in range(128):
    wob = math.sin(y * 0.14) * 5 + math.sin(y * 0.37) * 2
    wl[y, :] += wob
wl += rng.normal(0, 4.0, (128, 32, 1)).repeat(4, axis=1)
WALNUT_T = p.texture('tl_walnut', Image.fromarray(np.clip(wl, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.5)), plain=True)

# 5. Deep burgundy velvet (rich woven sheen, not flat/dirty)
vv = np.zeros((128, 128, 3), dtype=float)
vv[:, :] = (122, 24, 38)
for y in range(0, 128, 4):
    vv[y:y + 1, :] += 5
vv += rng.normal(0, 3.5, (128, 128, 1))
VELVET_T = p.texture('tl_velvet', Image.fromarray(np.clip(vv, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.4)), plain=True)

# 6. Brushed brass / gold metal (for cups, trophy figures, picture lamps, brackets)
gd = np.zeros((128, 128, 3), dtype=float)
for y in range(128):
    band = 18 * math.sin(y * 0.049) + 8 * math.cos(y * 0.14)
    gd[y, :] = (224 + band, 178 + band * 0.85, 58 + band * 0.4)
gd += rng.normal(0, 3.0, (128, 128, 1))
GOLD_T = p.texture('tl_gold', Image.fromarray(np.clip(gd, 0, 255).astype(np.uint8)), plain=True)

# 7. Brushed silver / steel / pewter (tinting via vertex colour lets one texture serve chrome, silver, iron, machine green!)
mt = np.zeros((128, 128, 3), dtype=float)
for y in range(128):
    band = 14 * math.sin(y * 0.06)
    mt[y, :] = (196 + band, 198 + band, 202 + band)
mt += rng.normal(0, 3.5, (128, 128, 1))
METAL_T = p.texture('tl_metal', Image.fromarray(np.clip(mt, 0, 255).astype(np.uint8)), plain=True)

# 8. Satin sheen texture for ribbon rolls (vertex-coloured across crimson, blue, green, gold, purple, white -> 1 draw call!)
rb = np.zeros((64, 64, 3), dtype=float)
for y in range(64):
    sheen = 28 * math.sin(y * math.pi / 64)
    rb[y, :] = (210 + sheen, 210 + sheen, 210 + sheen)
for x in range(0, 64, 8):
    rb[:, x:x + 1] -= 18
RIBBON_T = p.texture('tl_ribbon', Image.fromarray(np.clip(rb, 0, 255).astype(np.uint8)), plain=True)

# 9. Clean woven burgundy shop runner with gold border (explicitly NOT looking like dirt!)
rn = Image.new('RGB', (256, 512), (118, 28, 38))
dr = ImageDraw.Draw(rn)
dr.rectangle((10, 0, 245, 511), outline=(212, 172, 72), width=6)
dr.rectangle((24, 0, 231, 511), outline=(176, 132, 48), width=2)
for y in range(32, 512, 64):
    dr.polygon([(128, y - 16), (168, y), (128, y + 16), (88, y)], outline=(188, 144, 58), width=2)
    dr.ellipse((121, y - 7, 135, y + 7), fill=(154, 46, 52), outline=(212, 172, 72))
rn_arr = np.asarray(rn, float) + rng.normal(0, 3.0, (512, 256, 1))
RUNNER_T = p.texture('tl_runner', Image.fromarray(np.clip(rn_arr, 0, 255).astype(np.uint8)), plain=True)

# 10. Crisp 1992 plaque board texture (dark walnut panel with 4 gleaming engraved championship brass plates)
pq = Image.new('RGB', (512, 512), (72, 44, 28))
dp = ImageDraw.Draw(pq)
dp.rectangle((6, 6, 505, 505), outline=(186, 142, 48), width=4)
plaques_data = [
    (26, 36, 240, 236, 'LAS VENTURAS', 'HORSESHOE OPEN', '1991 CHAMPION', 'G. HENDERSON'),
    (272, 36, 486, 236, 'RED COUNTY', 'BOWLING LEAGUE', 'HIGH SERIES 712', 'M. ALVAREZ'),
    (26, 276, 240, 476, 'BONE COUNTY', 'CHILI COOKOFF', 'BEST IN DESERT', 'DARLENE B.'),
    (272, 276, 486, 476, 'BAYSIDE YACHT', 'SPRING REGATTA', 'FIRST OVERALL', 'R. KOWALSKI'),
]
for x0, y0, x1, y1, l1, l2, l3, l4 in plaques_data:
    dp.rectangle((x0, y0, x1, y1), fill=(52, 30, 18), outline=(146, 102, 54), width=4)
    dp.rectangle((x0 + 14, y0 + 18, x1 - 14, y1 - 18), fill=(214, 174, 72), outline=(112, 82, 26), width=2)
    cx = (x0 + x1) / 2
    dp.text((cx, y0 + 48), l1, font=font(17, 'georgiab'), fill=(48, 32, 14), anchor='mm')
    dp.text((cx, y0 + 82), l2, font=font(15, 'arialbd'), fill=(66, 42, 18), anchor='mm')
    dp.line((x0 + 34, y0 + 106, x1 - 34, y0 + 106), fill=(112, 82, 26), width=2)
    dp.text((cx, y0 + 130), l3, font=font(13, 'arial'), fill=(48, 32, 14), anchor='mm')
    dp.text((cx, y0 + 158), l4, font=font(15, 'georgiab'), fill=(36, 22, 10), anchor='mm')
    for rx, ry in ((x0 + 21, y0 + 25), (x1 - 21, y0 + 25), (x0 + 21, y1 - 25), (x1 - 21, y1 - 25)):
        dp.ellipse((rx - 3, ry - 3, rx + 3, ry + 3), fill=(110, 78, 22))
PLAQUES_T = p.texture('tl_plaques', pq)

# 11. THE JOKE WALL: "UNCLAIMED / TYPOS — $3 OBO" (dry 1992 engraving mistakes!)
jk = Image.new('RGB', (512, 512), (66, 42, 28))
dj = ImageDraw.Draw(jk)
dj.rectangle((6, 6, 505, 505), outline=(198, 154, 54), width=4)
# Header strip
dj.rectangle((56, 22, 456, 82), fill=(104, 24, 34), outline=(224, 184, 72), width=3)
dj.text((256, 52), 'UNCLAIMED / TYPOS - $3 OBO', font=font(22, 'arialbd'), fill=(242, 228, 184), anchor='mm')
mistakes = [
    (22, 112, 244, 222, '1ST PLACE', 'SPELLING BEEE', '1991'),
    (268, 112, 490, 222, "WORLD'S", 'BEAST DAD', 'LOVE, KIDS'),
    (22, 246, 244, 356, 'LAS VENTURAS', 'BOWLNG CHMAP', '1989'),
    (268, 246, 490, 356, 'CONGRATS ON YOUR', 'RETIREMINT, GARY', '30 YERAS'),
    (22, 380, 244, 490, 'OFFICIAL', 'PARTICIPATION TORPHY', 'YOU TRIED'),
    (268, 380, 490, 490, 'NOTE TO ENGRAVER:', 'DO NOT ENGRAVE', 'THIS LINE'),
]
for i, (x0, y0, x1, y1, a, b, c) in enumerate(mistakes):
    tilt_col = (218, 178, 76) if i % 2 == 0 else (206, 208, 206)
    dj.rectangle((x0, y0, x1, y1), fill=tilt_col, outline=(88, 66, 32), width=3)
    cx = (x0 + x1) / 2
    dj.text((cx, y0 + 28), a, font=font(13, 'arialbd'), fill=(42, 28, 14), anchor='mm')
    fs = 17
    while fs > 11 and dj.textlength(b, font=font(fs, 'georgiab')) > (x1 - x0) - 22:
        fs -= 1
    dj.text((cx, y0 + 58), b, font=font(fs, 'georgiab'), fill=(120, 24, 24) if i in (0, 1, 5) else (36, 24, 14), anchor='mm')
    dj.text((cx, y0 + 88), c, font=font(12, 'arial'), fill=(58, 42, 24), anchor='mm')
    dj.ellipse((x1 - 26, y0 + 6, x1 - 6, y0 + 26), fill=(244, 232, 176), outline=(140, 38, 34), width=2)
    dj.text((x1 - 16, y0 + 16), '$3', font=font(10, 'arialbd'), fill=(132, 24, 24), anchor='mm')
MISTAKES_T = p.texture('tl_mistakes', jk)

# 12. Sawdust / brass shavings dust mat (subtle dusty patch under engraving machines)
dst = Image.new('RGB', (128, 128), (112, 74, 46))
dr_d = ImageDraw.Draw(dst)
d_rng = np.random.default_rng(109)
for _ in range(420):
    px, py = int(d_rng.normal(64, 28)), int(d_rng.normal(64, 28))
    if 0 <= px < 128 and 0 <= py < 128:
        col = (224, 196, 112) if d_rng.random() < 0.5 else (232, 218, 176)
        dr_d.ellipse((px, py, px + int(d_rng.integers(1, 4)), py + int(d_rng.integers(1, 3))), fill=col)
DUST_T = p.texture('tl_dust', dst.filter(ImageFilter.GaussianBlur(0.5)))

# 13. Signs
make_sign('tl_sign_ext', (1024, 256), BURGUNDY, [
    (0.38, 'DESERT CROWN', 0.44, GOLD_BRIGHT),
    (0.76, 'TROPHIES & ENGRAVING', 0.22, CREAM),
], border=GOLD_BRIGHT, face='georgiab')

make_sign('tl_sign_door', (512, 128), BURGUNDY, [
    (0.50, 'TROPHIES & ENGRAVING', 0.40, GOLD_BRIGHT),
], border=GOLD_BRIGHT, face='georgiab')

make_sign('tl_hours', (256, 256), CREAM, [
    (0.18, 'OPEN', 0.22, BURGUNDY),
    (0.44, 'Mon - Fri  9 - 6', 0.11, INK),
    (0.60, 'Saturday  10 - 4', 0.11, INK),
    (0.76, 'Sunday  Closed', 0.10, BURGUNDY),
    (0.90, 'Rush engraving available', 0.08, WALNUT_COL),
], border=BURGUNDY, face='arialbd')

make_sign('tl_price', (256, 128), CREAM, [
    (0.24, 'CUSTOM ENGRAVING', 0.16, BURGUNDY),
    (0.52, 'Plates  $6.50', 0.14, INK),
    (0.74, 'Brass Nameplate  $9', 0.13, INK),
], border=GOLD_DEEP, face='arialbd')

# 14. Master brass letter-template sheet for the engraving bench
tpl = Image.new('RGB', (256, 128), (62, 42, 24))
dt = ImageDraw.Draw(tpl)
dt.rectangle((4, 4, 251, 123), outline=GOLD_DEEP, width=2)
for r, line in enumerate(('ABCDEFGHIJKL', 'MNOPQRSTUVWX', 'YZ 0123456789')):
    for c, ch in enumerate(line):
        dt.text((16 + c * 19, 26 + r * 36), ch, font=font(20, 'arialbd'), fill=(228, 188, 78), anchor='mm')
TPL_T = p.texture('tl_tpl', tpl)

# ---------------------------------------------------------------------------------------------------- room shell (sloped ceiling!)
shell = sets.Set(p, 'room_shell', (0, 0, 0), 270, 0)
m = shell.mesh

def quad(pts, normal, tex, colour=(255, 255, 255), tile=1.2, light=1.0, fit=False):
    m.face(pts, normal, tex, colour, tile, light=light, fit=fit)

# Floor slab + front doorway threshold extending smoothly out to OUTER_FRONT (-2.875)
quad([(X0, Y0, F), (X1, Y0, F), (X1, Y1, F), (X0, Y1, F)], (0, 0, 1), FLOOR_T, tile=1.6)
quad([(DOOR_RAW[0], OUTER_FRONT, F), (DOOR_RAW[1], OUTER_FRONT, F), (DOOR_RAW[1], Y0, F), (DOOR_RAW[0], Y0, F)], (0, 0, 1), FLOOR_T, tile=1.6)
# Clean bronze threshold strip covering the 5.8 cm front step outside the door
m.box((DOOR_RAW[0], OUTER_FRONT - 0.04, GROUND), (DOOR_RAW[1], OUTER_FRONT + 0.02, F), METAL_T, (152, 122, 68), solid=True)
m.solid((X0 - 0.15, Y0 - 0.28, F - 0.12), (X1 + 0.15, Y1 + 0.15, F))

# Clean burgundy woven runner straight from inside the door toward the walnut plaque wall
quad([(DOOR_C - 0.56, Y0 + 0.08, F + 0.005), (DOOR_C + 0.56, Y0 + 0.08, F + 0.005),
      (DOOR_C + 0.56, 1.55, F + 0.005), (DOOR_C - 0.56, 1.55, F + 0.005)],
     (0, 0, 1), RUNNER_T, fit=True)

# Sloped plaster ceiling following building roof soffit
quad([(X0, Y0, C_FRONT), (X0, Y1, C_BACK), (X1, Y1, C_BACK), (X1, Y0, C_FRONT)], (0, -0.098, -0.995), CEIL_T, tile=1.8, light=1.18)

# Dark walnut ceiling beams following the slope (5 beams across x)
for bx in (-6.80, -4.60, -2.40, -0.20, 1.85):
    z0, z1 = C_FRONT, C_BACK
    bh = 0.11
    m.face([(bx - 0.07, Y0, z0 - bh), (bx + 0.07, Y0, z0 - bh), (bx + 0.07, Y1, z1 - bh), (bx - 0.07, Y1, z1 - bh)],
           (0, -0.098, -0.995), WALNUT_T, (196, 168, 138), 1.0)
    m.face([(bx - 0.07, Y0, z0), (bx - 0.07, Y0, z0 - bh), (bx - 0.07, Y1, z1 - bh), (bx - 0.07, Y1, z1)],
           (-1, 0, 0), WALNUT_T, (176, 148, 120), 1.0)
    m.face([(bx + 0.07, Y0, z0 - bh), (bx + 0.07, Y0, z0), (bx + 0.07, Y1, z1), (bx + 0.07, Y1, z1 - bh)],
           (1, 0, 0), WALNUT_T, (176, 148, 120), 1.0)

# Continuous floor-to-ceiling wallpaper walls (NO hip-height wainscot split -> avoids alike.py!)
# West wall (x = X0, normal +x, sloped top)
quad([(X0, Y0, F), (X0, Y1, F), (X0, Y1, C_BACK), (X0, Y0, C_FRONT)], (1, 0, 0), WALL_T, tile=1.4)
# East wall (x = X1, normal -x, sloped top)
quad([(X1, Y1, F), (X1, Y0, F), (X1, Y0, C_FRONT), (X1, Y1, C_BACK)], (-1, 0, 0), WALL_T, tile=1.4)
# Back wall (y = Y1, normal -y)
quad([(X0, Y1, F), (X1, Y1, F), (X1, Y1, C_BACK), (X0, Y1, C_BACK)], (0, -1, 0), WALL_T, tile=1.4)

# Front wall (y = Y0, normal +y) with exact holes for window WIN_RAW and door opening DOOR_RAW
front_holes = [(WIN_RAW[0], WIN_RAW[1], WIN_RAW[2], WIN_RAW[3]), (DOOR_RAW[0], DOOR_RAW[1], F, DOOR_RAW[3])]
fcuts = sorted({X0, X1, *(v for h in front_holes for v in h[:2])})
for u0, u1 in zip(fcuts, fcuts[1:]):
    gaps = sorted(h[2:] for h in front_holes if h[0] <= u0 + 1e-5 and h[1] >= u1 - 1e-5)
    z = F
    for g0, g1 in gaps + [(C_FRONT, C_FRONT)]:
        if g0 - z > 0.005:
            quad([(u1, Y0, z), (u0, Y0, z), (u0, Y0, g0), (u1, Y0, g0)], (0, 1, 0), WALL_T, tile=1.4)
        z = max(z, g1)

# Dark walnut skirting board (12 cm tall) & subtle ceiling cornice trim (no dado rail!)
m.box((X0, Y0, F), (X0 + 0.025, Y1, F + 0.12), WALNUT_T, (186, 158, 128))
m.box((X1 - 0.025, Y0, F), (X1, Y1, F + 0.12), WALNUT_T, (186, 158, 128))
m.box((X0, Y1 - 0.025, F), (X1, Y1, F + 0.12), WALNUT_T, (186, 158, 128))
for u0, u1 in ((X0, WIN_RAW[0]), (WIN_RAW[1], DOOR_RAW[0]), (DOOR_RAW[1], X1)):
    m.box((u0, Y0, F), (u1, Y0 + 0.025, F + 0.12), WALNUT_T, (186, 158, 128))
m.box((X0, Y1 - 0.03, C_BACK - 0.07), (X1, Y1, C_BACK), WALNUT_T, (176, 148, 120))
m.box((X0, Y0, C_FRONT - 0.07), (X1, Y0 + 0.03, C_FRONT), WALNUT_T, (176, 148, 120))

# Outer back-wall & east-wall solid collision boxes so nothing walks out
m.solid((X0 - 0.12, Y0, F), (X0, Y1, C_FRONT))
m.solid((X1, Y0, F), (X1 + 0.12, Y1, C_FRONT))
m.solid((X0, Y1, F), (X1, Y1 + 0.12, C_BACK + 0.1))
m.solid((X0, Y0 - 0.12, C_FRONT), (X1, Y0, C_FRONT + 0.12))
for u0, u1 in zip(fcuts, fcuts[1:]):
    gaps = sorted(h[2:] for h in front_holes if h[0] <= u0 + 1e-5 and h[1] >= u1 - 1e-5)
    z = F
    for g0, g1 in gaps + [(C_FRONT, C_FRONT)]:
        if g0 - z > 0.005:
            m.solid((u0, Y0 - 0.12, z), (u1, Y0, g0))
        z = max(z, g1)

m.make()

# ---------------------------------------------------------------------------------------------------- cut vgnlowbuild12
# Only cut the door & window openings in the front wall — leave the sloped roof and outer walls 100% intact and watertight!
parts = []
vis_holes = [
    ((DOOR_RAW[0], OUTER_FRONT - 0.06, -1.885), (DOOR_RAW[1], Y0 + 0.02, DOOR_RAW[3])),
    ((WIN_RAW[0], OUTER_FRONT - 0.06, WIN_RAW[2]), (WIN_RAW[1], Y0 + 0.02, WIN_RAW[3])),
]
col_holes = [
    ((DOOR_RAW[0], OUTER_FRONT - 0.12, -1.90), (DOOR_RAW[1], Y0 + 0.05, DOOR_RAW[3])),
    ((WIN_RAW[0], OUTER_FRONT - 0.12, WIN_RAW[2]), (WIN_RAW[1], Y0 + 0.05, WIN_RAW[3])),
]
for q in B.parts:
    for lo, hi in vis_holes:
        q = cut.part(q, lo, hi, **p.in_building(B))
    parts.append(q)
# Stucco reveals around the cut door & window matching exterior vgsn_yelwall
parts.append(cut.frame((DOOR_RAW[0], OUTER_FRONT, -1.885), (DOOR_RAW[1], Y0, DOOR_RAW[3]), 1, 'vgsn_yelwall', uv=0.25))
parts.append(cut.frame((WIN_RAW[0], OUTER_FRONT, WIN_RAW[2]), (WIN_RAW[1], Y0, WIN_RAW[3]), 1, 'vgsn_yelwall', uv=0.25))

solid = B.collision
for lo, hi in col_holes:
    solid = cut.collision(solid, lo, hi, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- storefront window & portal door frame
sets.glass(p)
frames = sets.Set(p, 'win_door_frames', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'glass_panes', (0, 0, 0), 270, 0)
fm = frames.mesh
gm = glass.mesh

def pane(x0, x1, z0, z1, y=WIN_GLASS_Y):
    gm.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], (0, 1, 0), 'a51_glass', (212, 224, 232),
            uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    gm.solid((x0, y - 0.025, z0), (x1, y + 0.025, z1))

# Industrial street window matching ws_warehswin2 (slim slate-steel frame & mullions, wide clear sightlines!)
wx0, wx1, wz0, wz1 = WIN_RAW
fm.box((wx0, WIN_GLASS_Y - 0.04, wz0), (wx1, WIN_GLASS_Y + 0.04, wz0 + 0.045), METAL_T, SLATE_FRAME)
fm.box((wx0, WIN_GLASS_Y - 0.04, wz1 - 0.045), (wx1, WIN_GLASS_Y + 0.04, wz1), METAL_T, SLATE_FRAME)
fm.box((wx0, WIN_GLASS_Y - 0.04, wz0), (wx0 + 0.045, WIN_GLASS_Y + 0.04, wz1), METAL_T, SLATE_FRAME)
fm.box((wx1 - 0.045, WIN_GLASS_Y - 0.04, wz0), (wx1, WIN_GLASS_Y + 0.04, wz1), METAL_T, SLATE_FRAME)
# Transom crossbar & slender vertical mullions
for mx in (wx0 + (wx1 - wx0) * 0.25, wx0 + (wx1 - wx0) * 0.50, wx0 + (wx1 - wx0) * 0.75):
    fm.box((mx - 0.014, WIN_GLASS_Y - 0.025, wz0), (mx + 0.014, WIN_GLASS_Y + 0.025, wz1), METAL_T, SLATE_FRAME)
fm.box((wx0, WIN_GLASS_Y - 0.025, wz0 + 0.90), (wx1, WIN_GLASS_Y + 0.025, wz0 + 0.928), METAL_T, SLATE_FRAME)
fm.box((wx0, WIN_GLASS_Y - 0.025, wz1 - 0.48), (wx1, WIN_GLASS_Y + 0.025, wz1 - 0.452), METAL_T, SLATE_FRAME)
pane(wx0 + 0.04, wx1 - 0.04, wz0 + 0.04, wz1 - 0.04)

# Deep walnut interior window display ledge (projects inside at sill height z = wz0)
fm.box((wx0 - 0.06, Y0, wz0 - 0.055), (wx1 + 0.06, Y0 + 0.44, wz0), WALNUT_T, (196, 166, 134), solid=True)
fm.box((wx0 + 0.04, Y0 + 0.04, wz0), (wx1 - 0.04, Y0 + 0.40, wz0 + 0.018), VELVET_T, (255, 255, 255))

# Dark walnut portal doorway assembly: solid jambs + sidelights + glass transom filling DOOR_RAW exactly
dx0, dx1, dz0, dz1 = DOOR_RAW
DY = -2.735
# Left & right sidelight walnut bases (kickpanels below F + 0.62) + frames + glass panes
for sx0, sx1 in ((dx0, DOOR_X0), (DOOR_X1, dx1)):
    fm.box((sx0, OUTER_FRONT + 0.01, F - 0.01), (sx1, Y0, F + 0.62), WALNUT_T, (176, 144, 114), solid=True)
    fm.box((sx0, OUTER_FRONT + 0.01, DOOR_TOP - 0.03), (sx1, Y0, DOOR_TOP + 0.06), WALNUT_T, (176, 144, 114), solid=True)
    pane(sx0 + 0.03, sx1 - 0.03, F + 0.62, DOOR_TOP - 0.03, y=DY)
# Inner door jamb posts (overlapping door leaf by 3 cm on left/right/top so doorway seals cleanly!)
fm.box((dx0, OUTER_FRONT + 0.01, F - 0.01), (dx0 + 0.04, Y0, dz1), WALNUT_T, (164, 132, 102), solid=True)
fm.box((dx1 - 0.04, OUTER_FRONT + 0.01, F - 0.01), (dx1, Y0, dz1), WALNUT_T, (164, 132, 102), solid=True)
fm.box((DOOR_X0 - 0.04, OUTER_FRONT + 0.01, F + 0.62), (DOOR_X0 + 0.03, Y0, dz1), WALNUT_T, (164, 132, 102), solid=True)
fm.box((DOOR_X1 - 0.03, OUTER_FRONT + 0.01, F + 0.62), (DOOR_X1 + 0.04, Y0, dz1), WALNUT_T, (164, 132, 102), solid=True)
# Transom head bar & glass above the swinging door (overlaps top of door leaf by 3 cm)
fm.box((dx0, OUTER_FRONT + 0.01, DOOR_TOP - 0.03), (dx1, Y0, DOOR_TOP + 0.06), WALNUT_T, (164, 132, 102), solid=True)
fm.box((dx0, OUTER_FRONT + 0.01, dz1 - 0.05), (dx1, Y0, dz1 + 0.01), WALNUT_T, (164, 132, 102), solid=True)
pane(dx0 + 0.04, dx1 - 0.04, DOOR_TOP + 0.06, dz1 - 0.05, y=DY)

# Small OPEN/hours card hanging visibly inside the right sidelight glass
fm.box((DOOR_X1 + 0.06, DY + 0.03, F + 1.24), (dx1 - 0.06, DY + 0.045, F + 1.56), WALNUT_T, (186, 156, 126),
       faces={'y': dict(texture='tl_hours', colour=(255, 255, 255), fit=True)})

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging dark-wood-and-brass glass 'portal' door centered inside the [-2.617, -2.56] opening plane!
shop_door = p.door('portal', (DOOR_X0, -2.588, F), 0)

# Exterior signs (big burgundy-and-gold fascia sign on the blank projecting wing + door header sign)
def ext_sign(pos, facing, width, height, tex):
    _sd = 0.04
    _sv = np.array([
        [-width / 2, -_sd, -height / 2], [width / 2, -_sd, -height / 2],
        [width / 2, -_sd, height / 2], [-width / 2, -_sd, height / 2],
        [-width / 2, 0.01, -height / 2], [width / 2, 0.01, -height / 2],
        [width / 2, 0.01, height / 2], [-width / 2, 0.01, height / 2],
    ], float)
    _st = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4],
                    [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
    _smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
    _suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
    _sn = np.array([[0, -1, 0]] * 4 + [[0, 1, 0]] * 4, float)
    _sday = np.full((8, 4), 255, np.uint8)
    _smats = [
        dff.material(tex, (255, 255, 255, 255), (1.0, 0.0, 1.0)),
        dff.material(WALNUT_T, (186, 154, 124, 255), (1.0, 0.0, 1.0)),
    ]
    p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], pos)

ext_sign((3.65, -9.835, 0.25), 270, 3.80, 0.84, 'tl_sign_ext')
ext_sign((DOOR_C, OUTER_FRONT - 0.005, 1.32), 270, 2.00, 0.44, 'tl_sign_door')

# ---------------------------------------------------------------------------------------------------- trophy & prop builders
def gold_cup(tm, cx, cy, z, scale=1.0, silver=False, handles=True):
    """Gleaming two-handled championship cup on a dark walnut stepped plinth (low-poly crisp 6-sided silhouette)."""
    tex = METAL_T if silver else GOLD_T
    col = (232, 236, 240) if silver else (255, 250, 232)
    s = scale
    bw = 0.055 * s
    tm.box((cx - bw, cy - bw, z), (cx + bw, cy + bw, z + 0.046 * s), WALNUT_T, (148, 108, 76), skip='z')
    tm.box((cx - bw * 0.52, cy - bw - 0.004, z + 0.012 * s), (cx + bw * 0.52, cy - bw, z + 0.032 * s), GOLD_T, (246, 230, 168), skip='xz')
    tm.rod((cx, cy, z + 0.046 * s), (cx, cy, z + 0.120 * s), 0.016 * s, tex, col, sides=4, end_radius=0.011 * s)
    tm.rod((cx, cy, z + 0.120 * s), (cx, cy, z + 0.228 * s), 0.020 * s, tex, col, sides=6, end_radius=0.060 * s)
    if handles:
        for side in (-1, 1):
            x0, x1 = sorted((cx + side * 0.048 * s, cx + side * 0.074 * s))
            tm.box((x0, cy - 0.007 * s, z + 0.155 * s), (x1, cy + 0.007 * s, z + 0.214 * s), tex, col)


def bowling_trophy(tm, cx, cy, z, scale=1.0, pin_only=False):
    """Classic 1992 bowling pin or golden bowler figure on a glossy walnut pedestal (lean geometry)."""
    s = scale
    bw = 0.052 * s
    tm.box((cx - bw, cy - bw, z), (cx + bw, cy + bw, z + 0.046 * s), WALNUT_T, (140, 98, 68), skip='z')
    tm.box((cx - bw * 0.50, cy - bw - 0.004, z + 0.012 * s), (cx + bw * 0.50, cy - bw, z + 0.032 * s), GOLD_T, (246, 232, 168), skip='xz')
    if pin_only:
        tm.rod((cx, cy, z + 0.046 * s), (cx, cy, z + 0.165 * s), 0.028 * s, WALL_T, (250, 246, 236), sides=6, end_radius=0.038 * s)
        tm.rod((cx, cy, z + 0.165 * s), (cx, cy, z + 0.212 * s), 0.038 * s, VELVET_T, (226, 48, 48), sides=6, end_radius=0.018 * s)
        tm.rod((cx, cy, z + 0.212 * s), (cx, cy, z + 0.258 * s), 0.018 * s, WALL_T, (250, 246, 236), sides=6, end_radius=0.024 * s)
    else:
        for dx in (-0.028 * s, 0.028 * s):
            tm.box((cx + dx - 0.008 * s, cy - 0.008 * s, z + 0.046 * s), (cx + dx + 0.008 * s, cy + 0.008 * s, z + 0.190 * s), GOLD_T, (255, 246, 210), skip='z')
        tm.box((cx - bw * 0.8, cy - bw * 0.65, z + 0.190 * s), (cx + bw * 0.8, cy + bw * 0.65, z + 0.210 * s), WALNUT_T, (162, 122, 86))
        tm.box((cx - 0.015 * s, cy - 0.014 * s, z + 0.210 * s), (cx + 0.015 * s, cy + 0.014 * s, z + 0.278 * s), GOLD_T, (255, 246, 200), skip='z')
        tm.box((cx - 0.013 * s, cy - 0.013 * s, z + 0.278 * s), (cx + 0.013 * s, cy + 0.013 * s, z + 0.308 * s), GOLD_T, (255, 246, 200))
        tm.box((cx + 0.015 * s, cy - 0.009 * s, z + 0.244 * s), (cx + 0.046 * s, cy + 0.009 * s, z + 0.264 * s), METAL_T, (52, 54, 60))


def shield_plaque(tm, cx, cy, z, w=0.22, h=0.28):
    """Standing dark walnut shield plaque on easel back with brass face plate."""
    tm.box((cx - w / 2, cy, z), (cx + w / 2, cy + 0.024, z + h), WALNUT_T, (148, 108, 76))
    tm.box((cx - w * 0.36, cy - 0.005, z + h * 0.20), (cx + w * 0.36, cy + 0.002, z + h * 0.80), GOLD_T, (248, 232, 168))


def shelf_unit(name, pos, facing, width=3.20, height=2.56, levels=5, seed=0):
    """Floor-to-ceiling walnut trophy shelving unit stocked with golden cups, bowling figures, and plaques."""
    s = sets.Set(p, name, pos, facing, seed)
    tm = s.mesh
    hw = width / 2
    depth = 0.42
    # Backboard lined with rich burgundy velvet panels!
    tm.box((-hw, -0.02, 0.0), (hw, 0.0, height), WALNUT_T, (148, 106, 74))
    tm.box((-hw + 0.05, -0.032, 0.14), (hw - 0.05, -0.02, height - 0.08), VELVET_T, (255, 255, 255))
    # Uprights + top crown cornice
    n_bays = max(1, round(width / 1.08))
    for i in range(n_bays + 1):
        ux = -hw + i * (width / n_bays)
        tm.box((ux - 0.022, -depth, 0.0), (ux + 0.022, 0.0, height), WALNUT_T, (164, 122, 86))
    tm.box((-hw - 0.03, -depth - 0.03, height - 0.07), (hw + 0.03, 0.0, height + 0.02), WALNUT_T, (152, 112, 78))
    # Base plinth
    tm.box((-hw, -depth, 0.0), (hw, 0.0, 0.12), WALNUT_T, (132, 92, 62))
    # Shelves stocked tightly across every bay
    rng_s = np.random.default_rng(seed + 500)
    shelf_zs = [0.12 + k * ((height - 0.50) / (levels - 1)) for k in range(levels)]
    for li, sz in enumerate(shelf_zs):
        tm.box((-hw + 0.02, -depth, sz), (hw - 0.02, -0.02, sz + 0.028), WALNUT_T, (186, 144, 104))
        # Trim brass strip on front lip of shelf
        tm.box((-hw + 0.02, -depth - 0.004, sz + 0.006), (hw - 0.02, -depth, sz + 0.022), GOLD_T, (240, 214, 130))
        top = sz + 0.028
        for bi in range(n_bays):
            bx0 = -hw + bi * (width / n_bays) + 0.14
            bx1 = -hw + (bi + 1) * (width / n_bays) - 0.14
            spots = np.linspace(bx0, bx1, 3)
            for si, sx in enumerate(spots):
                kind = (li * 3 + bi * 2 + si + seed) % 5
                sc = float(rng_s.uniform(0.95, 1.32))
                if kind == 0:
                    gold_cup(tm, sx, -0.22, top, scale=sc, silver=False, handles=True)
                elif kind == 1:
                    bowling_trophy(tm, sx, -0.22, top, scale=sc * 0.96, pin_only=False)
                elif kind == 2:
                    bowling_trophy(tm, sx, -0.22, top, scale=sc * 1.05, pin_only=True)
                elif kind == 3:
                    gold_cup(tm, sx, -0.22, top, scale=sc * 1.08, silver=True, handles=True)
                else:
                    shield_plaque(tm, sx, -0.14, top, w=0.20, h=0.26)
    tm.solid((-hw, -depth, 0.0), (hw, 0.0, height))
    s.occupies((-hw, -depth, 0.0), (hw, 0.0, height))
    tm.make()


def brass_picture_lamp(name, cx, cy, z, width=0.88):
    """3D brass wall-mounted picture lamp arching cleanly into the room over framed plaque boards."""
    s = sets.Set(p, name, (cx, cy, z), 270, 88)
    lm = s.mesh
    # With facing=270, local -y points toward building -y (into room from back wall!).
    lm.box((-0.14, -0.025, -0.04), (0.14, 0.0, 0.04), GOLD_T, (242, 212, 118))
    for dx in (-width * 0.28, width * 0.28):
        lm.rod((dx * 0.35, -0.02, 0.0), (dx * 0.35, -0.22, 0.05), 0.010, GOLD_T, (248, 224, 134), sides=6)
        lm.rod((dx * 0.35, -0.22, 0.05), (dx * 0.35, -0.26, 0.01), 0.010, GOLD_T, (248, 224, 134), sides=6)
    lm.rod((-width / 2, -0.26, -0.01), (width / 2, -0.26, -0.01), 0.036, GOLD_T, (250, 228, 138), sides=8)
    lm.box((-width * 0.44, -0.28, -0.048), (width * 0.44, -0.24, -0.032), WALL_T, (255, 240, 190), light=1.85)
    lm.make()


# ---------------------------------------------------------------------------------------------------- shelving & window display
# Back-west floor-to-ceiling trophy wall (height 2.58 m under 2.71 m ceiling!)
shelf_unit('back_trophy_shelves', (-5.58, Y1, F), 270, width=3.36, height=2.58, levels=4, seed=11)
# West wall floor-to-ceiling trophy wall (height 2.66 m under sloped 2.71..3.22 m ceiling!)
shelf_unit('west_trophy_shelves', (X0, 0.12, F), 0, width=3.56, height=2.66, levels=4, seed=23)

# Window display cups sitting on the deep burgundy velvet sill facing the street
wd = sets.Set(p, 'window_cups', (0, 0, 0), 270, 31)
wm = wd.mesh
gold_cup(wm, -6.58, Y0 + 0.22, wz0 + 0.018, scale=1.22, silver=False, handles=True)
bowling_trophy(wm, -6.18, Y0 + 0.24, wz0 + 0.018, scale=1.08, pin_only=True)
gold_cup(wm, -5.80, Y0 + 0.20, wz0 + 0.018, scale=1.52, silver=False, handles=True)
bowling_trophy(wm, -5.42, Y0 + 0.24, wz0 + 0.018, scale=1.10, pin_only=False)
gold_cup(wm, -5.06, Y0 + 0.22, wz0 + 0.018, scale=1.18, silver=True, handles=True)
wm.make()

# ---------------------------------------------------------------------------------------------------- back plaque wall & JOKE wall
# Walnut low console cabinet under the plaque wall (y = 2.18..2.60, x = -3.65..-0.15, h = 0.80 m)
con = sets.Set(p, 'plaque_console', (-1.90, Y1, F), 270, 41)
cm = con.mesh
cm.box((-1.75, -0.42, 0.0), (1.75, 0.0, 0.78), WALNUT_T, (152, 110, 76))
for dx in (-1.20, -0.40, 0.40, 1.20):
    cm.box((dx - 0.34, -0.435, 0.12), (dx + 0.34, -0.415, 0.68), WALNUT_T, (176, 134, 96))
    cm.box((dx + 0.20, -0.45, 0.36), (dx + 0.23, -0.43, 0.48), GOLD_T, (240, 212, 120))
cm.box((-1.79, -0.45, 0.78), (1.79, 0.0, 0.83), WALNUT_T, (182, 140, 102))
# Presentation velvet trophy boxes & sample walnut plinths neatly stacked on top
for bx, bw, col in ((-1.35, 0.26, (255, 255, 255)), (-0.98, 0.24, (230, 218, 222)), (0.95, 0.28, (255, 255, 255))):
    cm.box((bx - bw / 2, -0.32, 0.83), (bx + bw / 2, -0.10, 0.90), VELVET_T, col)
    cm.box((bx - bw / 2, -0.324, 0.865), (bx + bw / 2, -0.096, 0.875), GOLD_T, (240, 214, 130))
# Sample brass nameplate easel + two display cups on the console
gold_cup(cm, -0.25, -0.24, 0.83, scale=1.18, silver=False, handles=True)
gold_cup(cm, 0.28, -0.22, 0.83, scale=1.08, silver=True, handles=True)
cm.box((1.30, -0.34, 0.83), (1.60, -0.31, 1.00), WALNUT_T, (172, 132, 94),
       faces={'y': dict(texture='tl_price', colour=(255, 255, 255), fit=True)})
cm.solid((-1.79, -0.45, 0.0), (1.79, 0.0, 0.83))
con.occupies((-1.79, -0.45, 0.0), (1.79, 0.0, 1.05))
cm.make()

# Framed Walnut Championship Plaque Board (left half) + "UNCLAIMED / TYPOS" Joke Wall (right half)
def hang_board(name, cx, cy, cz, w, h, tex, facing=270):
    s = sets.Set(p, name, (cx, cy, F), facing, 44)
    z0, z1 = cz - F - h / 2, cz - F + h / 2
    s.mesh.box((-w / 2 - 0.03, -0.04, z0 - 0.03), (w / 2 + 0.03, 0.0, z1 + 0.03), WALNUT_T, (132, 92, 62))
    s.mesh.face([(-w / 2, -0.045, z0), (w / 2, -0.045, z0), (w / 2, -0.045, z1), (-w / 2, -0.045, z1)],
                (0, -1, 0), tex, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.18)
    s.mesh.make()

hang_board('plaque_wall', -2.72, Y1, F + 1.80, 1.54, 1.14, PLAQUES_T, facing=270)
hang_board('mistakes_wall', -1.04, Y1, F + 1.80, 1.50, 1.12, MISTAKES_T, facing=270)

# Two gleaming brass picture lamps mounted directly above the plaque & mistake boards!
brass_picture_lamp('lamp_plaques', -2.72, Y1, F + 2.47, width=1.08)
brass_picture_lamp('lamp_mistakes', -1.04, Y1, F + 2.47, width=1.08)

# ---------------------------------------------------------------------------------------------------- central velvet showcase island
# Positioned cleanly in center-west lobby: x = -5.85..-3.85 (2.00 m), y = -0.35..+0.55 (0.90 m)
# Clearances: 2.27 m from front door, 1.63 m from back shelves, 1.57 m from west shelves, 2.75 m to service counter!
isl = sets.Set(p, 'velvet_island', (-4.85, 0.10, F), 270, 51)
vm = isl.mesh
# Walnut base cabinet with brass kickplate & recessed panels
vm.box((-1.00, -0.45, 0.0), (1.00, 0.45, 0.86), WALNUT_T, (148, 108, 74))
vm.box((-1.01, -0.46, 0.0), (1.01, 0.46, 0.08), GOLD_T, (212, 174, 82))
for sx in (-0.62, 0.0, 0.62):
    vm.box((sx - 0.25, -0.46, 0.16), (sx + 0.25, 0.46, 0.74), WALNUT_T, (168, 128, 92))
# Rich burgundy velvet top deck + two stepped velvet display risers!
vm.box((-1.03, -0.48, 0.86), (1.03, 0.48, 0.90), WALNUT_T, (186, 144, 104))
vm.box((-0.96, -0.42, 0.90), (0.96, 0.42, 0.93), VELVET_T, (255, 255, 255))
vm.box((-0.62, -0.24, 0.93), (0.62, 0.24, 1.07), VELVET_T, (255, 255, 255))
vm.box((-0.24, -0.18, 1.07), (0.24, 0.18, 1.21), VELVET_T, (255, 255, 255))
# Corner brass stanchions & slim brass glass-case frame
for cx in (-0.96, 0.96):
    for cy in (-0.42, 0.42):
        vm.box((cx - 0.015, cy - 0.015, 0.90), (cx + 0.015, cy + 0.015, 1.62), GOLD_T, (238, 206, 110))
vm.box((-0.975, -0.435, 1.60), (0.975, -0.405, 1.63), GOLD_T, (238, 206, 110))
vm.box((-0.975, 0.405, 1.60), (0.975, 0.435, 1.63), GOLD_T, (238, 206, 110))
vm.box((-0.975, -0.435, 1.60), (-0.945, 0.435, 1.63), GOLD_T, (238, 206, 110))
vm.box((0.945, -0.435, 1.60), (0.975, 0.435, 1.63), GOLD_T, (238, 206, 110))
# Crown jewel hero trophies inside the velvet case!
gold_cup(vm, 0.0, 0.0, 1.21, scale=1.52, silver=False, handles=True)          # giant championship cup!
gold_cup(vm, -0.42, 0.0, 1.07, scale=1.22, silver=True, handles=True)
bowling_trophy(vm, 0.42, 0.0, 1.07, scale=1.18, pin_only=False)
# Open velvet medal presentation boxes on the lower deck
for mx in (-0.78, 0.78):
    vm.box((mx - 0.12, -0.18, 0.93), (mx + 0.12, 0.12, 0.97), VELVET_T, (226, 206, 212))
    vm.rod((mx, -0.02, 0.97), (mx, -0.02, 0.985), 0.052, GOLD_T, (252, 224, 112), sides=10)
    vm.box((mx - 0.03, -0.15, 0.97), (mx + 0.03, -0.06, 0.982), RIBBON_T, (44, 78, 178))
vm.solid((-1.03, -0.48, 0.0), (1.03, 0.48, 1.63))
isl.occupies((-1.03, -0.48, 0.0), (1.03, 0.48, 1.65))
vm.make()

# Vertical glass panels on the showcase island (solid walnut top avoided for clean visibility!)
igl = sets.Set(p, 'island_glass', (-4.85, 0.10, F), 270, 52)
igm = igl.mesh
for q, n in (
    ([(-0.96, -0.42, 0.90), (0.96, -0.42, 0.90), (0.96, -0.42, 1.60), (-0.96, -0.42, 1.60)], (0, -1, 0)),
    ([(0.96, 0.42, 0.90), (-0.96, 0.42, 0.90), (-0.96, 0.42, 1.60), (0.96, 0.42, 1.60)], (0, 1, 0)),
    ([(-0.96, 0.42, 0.90), (-0.96, -0.42, 0.90), (-0.96, -0.42, 1.60), (-0.96, 0.42, 1.60)], (-1, 0, 0)),
    ([(0.96, -0.42, 0.90), (0.96, 0.42, 0.90), (0.96, 0.42, 1.60), (0.96, -0.42, 1.60)], (1, 0, 0)),
):
    igm.face(q, n, 'a51_glass', (218, 228, 234), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
igm.make(glass=True)

# ---------------------------------------------------------------------------------------------------- walnut checkout counter
# Runs N-S at x = -0.60, y = -1.40 to +0.75 (2.15 m long), facing west (-x) toward the showroom & velvet island!
# With facing=180: local -y is WEST (customer), +y is EAST (clerk), +x is SOUTH, -x is NORTH.
CTR_X, CTR_Y = -0.60, -0.32
ctr = sets.Set(p, 'shop_counter', (CTR_X, CTR_Y, F), 180, 61)
cm2 = ctr.mesh
cm2.box((-1.08, -0.36, 0.0), (1.08, 0.34, 0.90), WALNUT_T, (152, 110, 76))
cm2.box((-1.09, -0.37, 0.0), (1.09, -0.35, 0.09), GOLD_T, (206, 168, 76))
for u in (-0.70, 0.0, 0.70):
    cm2.box((u - 0.28, -0.375, 0.16), (u + 0.28, -0.355, 0.80), WALNUT_T, (176, 134, 96))
cm2.box((-1.12, -0.40, 0.90), (1.12, 0.38, 0.95), WALNUT_T, (192, 150, 112))
# Brass desk bell, ledger/order book, sample brass plate tray, small burgundy presentation box on counter
cm2.rod((0.72, -0.18, 0.95), (0.72, -0.18, 1.005), 0.048, GOLD_T, (248, 224, 128), sides=10)
cm2.rod((0.72, -0.18, 1.005), (0.72, -0.18, 1.022), 0.014, GOLD_T, (248, 224, 128), sides=6)
# Open order book facing the customer
cm2.box((0.18, -0.26, 0.95), (0.50, 0.04, 0.978), WALL_T, (246, 238, 218))
cm2.box((0.17, -0.27, 0.948), (0.51, 0.05, 0.960), VELVET_T, (255, 255, 255))
# Small sample trophy & mug for the shopkeeper
gold_cup(cm2, 0.92, -0.12, 0.95, scale=0.88, silver=False, handles=True)
cm2.solid((-1.12, -0.40, 0.0), (1.12, 0.38, 0.95))
ctr.occupies((-1.12, -0.40, 0.0), (1.12, 0.38, 1.08))
cm2.make()

# Retro till 2422 (NOT 2369 — avoids alike.py!). Keys at +y in model space -> facing 180 turns keys to +x (clerk!).
till_s = sets.Set(p, 'till_2422', (CTR_X + 0.06, CTR_Y + 0.56, F + 0.95), 180, 2422)
till_s.game(2422, 0, 0, 0)
# Desk telephone for taking league trophy orders
sets.telephone(p, (CTR_X + 0.08, CTR_Y - 0.14, F + 0.95), 0, (46, 44, 42))

# ---------------------------------------------------------------------------------------------------- dusty engraving workshop corner
# L-shaped bench in the east-back corner: back leg x = 0.28..2.26, y = 1.88..2.58; east return x = 1.56..2.26, y = -0.35..1.88
def engraving_machine(em, cx, cy, z, scale=1.0, yaw=0.0):
    """1992 bench-top pantograph engraving machine with vise, brass plate, stylus arm, and shavings."""
    s = scale
    # Cast-iron olive-green baseplate + dovetail X-Y clamping table
    em.box((cx - 0.24 * s, cy - 0.22 * s, z), (cx + 0.24 * s, cy + 0.22 * s, z + 0.045 * s), METAL_T, MACHINE_GREEN)
    em.box((cx - 0.21 * s, cy - 0.06 * s, z + 0.045 * s), (cx + 0.21 * s, cy + 0.16 * s, z + 0.088 * s), METAL_T, (148, 152, 156))
    # Brass plate clamped in vise
    em.box((cx - 0.12 * s, cy + 0.01 * s, z + 0.088 * s), (cx + 0.12 * s, cy + 0.09 * s, z + 0.102 * s), GOLD_T, (248, 224, 130))
    # Heavy rear cast-iron upright column + motor head
    em.box((cx - 0.07 * s, cy + 0.12 * s, z + 0.045 * s), (cx + 0.07 * s, cy + 0.21 * s, z + 0.42 * s), METAL_T, MACHINE_GREEN)
    em.rod((cx, cy + 0.10 * s, z + 0.34 * s), (cx, cy + 0.10 * s, z + 0.46 * s), 0.052 * s, METAL_T, (84, 90, 96), sides=8)
    # Articulated pantograph arms reaching down to the vise!
    em.rod((cx - 0.06 * s, cy + 0.14 * s, z + 0.36 * s), (cx - 0.14 * s, cy - 0.06 * s, z + 0.26 * s), 0.010 * s, METAL_T, (206, 210, 214), sides=6)
    em.rod((cx + 0.06 * s, cy + 0.14 * s, z + 0.36 * s), (cx + 0.12 * s, cy - 0.08 * s, z + 0.26 * s), 0.010 * s, METAL_T, (206, 210, 214), sides=6)
    em.rod((cx - 0.14 * s, cy - 0.06 * s, z + 0.26 * s), (cx, cy + 0.04 * s, z + 0.18 * s), 0.010 * s, METAL_T, (206, 210, 214), sides=6)
    em.rod((cx + 0.12 * s, cy - 0.08 * s, z + 0.26 * s), (cx, cy + 0.04 * s, z + 0.18 * s), 0.010 * s, METAL_T, (206, 210, 214), sides=6)
    # Cutter spindle dropping right onto the brass plate
    em.rod((cx, cy + 0.04 * s, z + 0.102 * s), (cx, cy + 0.04 * s, z + 0.24 * s), 0.016 * s, METAL_T, (226, 230, 234), sides=8)
    # Micrometer handwheel on side
    em.rod((cx + 0.21 * s, cy + 0.04 * s, z + 0.066 * s), (cx + 0.27 * s, cy + 0.04 * s, z + 0.066 * s), 0.032 * s, METAL_T, (56, 58, 62), sides=8)
    # Visible pale brass/wood engraving dust & shavings patch around the vise!
    em.face([(cx - 0.32 * s, cy - 0.28 * s, z + 0.004), (cx + 0.32 * s, cy - 0.28 * s, z + 0.004),
             (cx + 0.32 * s, cy + 0.12 * s, z + 0.004), (cx - 0.32 * s, cy + 0.12 * s, z + 0.004)],
            (0, 0, 1), DUST_T, fit=True)

wb = sets.Set(p, 'engraving_bench', (0, 0, F), 270, 71)
eb = wb.mesh
# Back bench leg: x = 0.28..2.26, y = 1.88..2.58, height = 0.88 m
eb.box((0.28, 1.88, 0.82), (2.26, 2.58, 0.88), WALNUT_T, (176, 138, 102))
for lx in (0.34, 2.16):
    for ly in (1.94, 2.48):
        eb.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.82), METAL_T, (64, 68, 72))
eb.box((0.36, 1.96, 0.24), (2.18, 2.50, 0.27), WALNUT_T, (148, 114, 82))
# East return leg: x = 1.56..2.26, y = -0.35..1.88, height = 0.88 m
eb.box((1.56, -0.35, 0.82), (2.26, 1.88, 0.88), WALNUT_T, (176, 138, 102))
for lx in (1.62, 2.16):
    for ly in (-0.28, 0.78):
        eb.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.82), METAL_T, (64, 68, 72))
eb.box((1.64, -0.26, 0.24), (2.18, 1.86, 0.27), WALNUT_T, (148, 114, 82))

# Two engraving machines with dust patches!
engraving_machine(eb, 1.02, 2.24, 0.88, scale=1.08)
engraving_machine(eb, 1.90, 0.92, 0.88, scale=0.96)
# Master brass letter-template sheet on back wall over machine 1
eb.box((0.50, 2.54, 1.48), (1.46, 2.59, 1.96), WALNUT_T, (148, 108, 74))
eb.face([(0.52, 2.535, 1.50), (1.44, 2.535, 1.50), (1.44, 2.535, 1.94), (0.52, 2.535, 1.94)],
        (0, -1, 0), TPL_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
# Small dust patch on floor right beneath the bench
eb.face([(0.60, 1.25, 0.004), (1.50, 1.25, 0.004), (1.50, 1.95, 0.004), (0.60, 1.95, 0.004)],
        (0, 0, 1), DUST_T, fit=True)
# Brass polish tins & cutting oil can on the east return
for cy, h, r, col in ((0.18, 0.14, 0.052, (206, 168, 62)), (0.00, 0.16, 0.048, (176, 48, 44)), (-0.18, 0.12, 0.056, (216, 212, 198))):
    eb.rod((1.96, cy, 0.88), (1.96, cy, 0.88 + h), r, METAL_T, col, sides=8)
# Wall shelf over the east return bench with spare blank walnut boards
eb.box((1.96, -0.20, 1.62), (2.28, 1.65, 1.66), WALNUT_T, (164, 124, 88))
for by in (0.12, 0.48, 0.86, 1.24):
    eb.box((2.02, by - 0.11, 1.66), (2.22, by + 0.11, 1.92), WALNUT_T, (148, 108, 74))
# Green enamel gooseneck task lamp arching over machine 1
eb.rod((0.72, 2.48, 0.88), (0.72, 2.48, 1.38), 0.014, METAL_T, (186, 190, 194), sides=6)
eb.rod((0.72, 2.48, 1.38), (0.98, 2.20, 1.48), 0.012, METAL_T, (186, 190, 194), sides=6)
eb.rod((0.98, 2.20, 1.48), (0.98, 2.20, 1.40), 0.095, METAL_T, (48, 108, 68), sides=10, end_radius=0.040)
eb.rod((0.98, 2.20, 1.40), (0.98, 2.20, 1.38), 0.036, WALL_T, (255, 240, 186), sides=8)

eb.solid((0.28, 1.88, 0.0), (2.26, 2.58, 0.88))
eb.solid((1.56, -0.35, 0.0), (2.26, 1.88, 0.88))
wb.occupies((0.28, 1.88, 0.0), (2.26, 2.58, 1.96))
wb.occupies((1.56, -0.35, 0.0), (2.26, 1.88, 1.92))
eb.make()

# Wooden stool tucked in front of engraving machine 1 (no forced front)
stool_s = sets.Set(p, 'engraving_stool', (1.12, 1.56, F), 90, 1716)
stool_s.game(1716, 0, 0, 0)
stool_s.solid_game(p.room[-1], 0, 0)
stool_s.mesh.make()

# ---------------------------------------------------------------------------------------------------- colorful satin ribbon rolls rack
# Mounted on the east wall (x = 2.28, y = -2.35..-0.55), 3 tiers of horizontal brass spindles holding 18 satin ribbon rolls!
rib = sets.Set(p, 'ribbon_rack', (X1, -1.45, F), 180, 81)
rm = rib.mesh
# Walnut upright side cheeks + backer board
rm.box((-0.88, -0.04, 0.0), (0.88, 0.0, 2.22), WALNUT_T, (152, 112, 78))
rm.box((-0.90, -0.30, 0.0), (-0.84, 0.0, 2.22), WALNUT_T, (166, 126, 90))
rm.box((0.84, -0.30, 0.0), (0.90, 0.0, 2.22), WALNUT_T, (166, 126, 90))
rm.box((-0.92, -0.32, 2.18), (0.92, 0.0, 2.26), WALNUT_T, (152, 112, 78))
rm.box((-0.88, -0.28, 0.0), (0.88, 0.0, 0.65), WALNUT_T, (138, 98, 66))   # base storage box for extra rolls

RIB_COLS = (
    (176, 30, 42),   # crimson
    (36, 72, 168),   # royal blue
    (36, 118, 68),   # emerald
    (226, 178, 48),  # championship gold
    (112, 46, 134),  # royal purple
    (242, 236, 222), # ivory white
)
for ti, tz in enumerate((0.92, 1.38, 1.84)):
    # Horizontal brass spindle rod
    rm.rod((-0.86, -0.22, tz), (0.86, -0.22, tz), 0.012, GOLD_T, (242, 214, 120), sides=6)
    for ri in range(6):
        rx = -0.68 + ri * 0.272
        col = RIB_COLS[(ri + ti * 2) % len(RIB_COLS)]
        # Wide satin ribbon roll with cardboard flanges
        rm.rod((rx - 0.072, -0.22, tz), (rx + 0.072, -0.22, tz), 0.095, RIBBON_T, col, sides=6)
        rm.rod((rx - 0.076, -0.22, tz), (rx - 0.070, -0.22, tz), 0.106, WALL_T, (236, 228, 210), sides=6)
        rm.rod((rx + 0.070, -0.22, tz), (rx + 0.076, -0.22, tz), 0.106, WALL_T, (236, 228, 210), sides=6)
        # Trailing ribbon strip hanging gracefully down!
        rm.face([(rx - 0.036, -0.28, tz - 0.26), (rx + 0.036, -0.28, tz - 0.26),
                 (rx + 0.036, -0.28, tz - 0.02), (rx - 0.036, -0.28, tz - 0.02)],
                (0, -1, 0), RIBBON_T, col, fit=True)

rm.solid((-0.92, -0.32, 0.0), (0.92, 0.0, 2.26))
rib.occupies((-0.92, -0.32, 0.0), (0.92, 0.0, 2.26))
rm.make()

# Small customer side chair tucked cleanly against front-right blank wall (off runner & clear of door!)
chr_s = sets.Set(p, 'waiting_chair', (-0.95, -2.18, F), 180, 1720)
chr_s.game(1720, 0, 0, 0)  # front is -y; facing 180 points +y (north into showroom)
chr_s.solid_game(p.room[-1], 0, 0)
chr_s.mesh.make()

# ---------------------------------------------------------------------------------------------------- brass dome/globe ceiling lamps (NO kb_lightshade!)
lamps = sets.Set(p, 'brass_ceiling_lamps', (0, 0, 0), 270, 91)
lm_m = lamps.mesh
for lx, ly in ((-5.0, -0.80), (-2.30, -0.45), (0.55, 0.25)):
    cz = ceil_z(ly)
    hang = cz - 0.36
    # Brass canopy rosette + downrod + brass bell gallery + frosted opal glass globe
    lm_m.rod((lx, ly, cz - 0.04), (lx, ly, cz), 0.095, GOLD_T, (240, 212, 120), sides=8)
    lm_m.rod((lx, ly, hang + 0.14), (lx, ly, cz - 0.04), 0.014, GOLD_T, (240, 212, 120), sides=6)
    lm_m.rod((lx, ly, hang + 0.09), (lx, ly, hang + 0.14), 0.068, GOLD_T, (248, 224, 134), sides=8, end_radius=0.040)
    lm_m.rod((lx, ly, hang - 0.08), (lx, ly, hang + 0.09), 0.115, WALL_T, (255, 242, 206), sides=10, end_radius=0.145)
    lm_m.rod((lx, ly, hang - 0.13), (lx, ly, hang - 0.08), 0.060, WALL_T, (255, 244, 214), sides=8, end_radius=0.115)
lm_m.make()

# ---------------------------------------------------------------------------------------------------- people (Clerk + rotating shoppers + Engraver!)
CLERK = (0.18, -0.35)
PAY = (-1.58, -0.35)
ENGRAVER = (0.48, 1.25)  # standing clearly beside the engraving bench looking at machine 1

# Walking graph for [Shop.TrophiesLV]: straight, >= 0.90 m clear legs!
NODES = [
    (-2.735, -12.80),  # 1 outside driveway apron on public sidewalk (clear line to hidden corner exits!)
    (-2.735, -1.75),   # 2 inside lobby clear of swinging door
    (-2.735, 0.25),    # 3 center lobby facing velvet case & plaque wall
    (-2.65, 1.35),     # 4 admiring walnut plaques
    (-1.05, 1.35),     # 5 admiring UNCLAIMED/TYPOS joke wall
    (-1.58, -0.35),    # 6 checkout counter pay spot
    (-4.85, 1.38),     # 7 behind velvet case looking at tall back trophy wall
    (-6.60, 0.12),     # 8 browsing west floor-to-ceiling trophy shelves
    (-6.60, -1.35),    # 9 near front window & trophy display
    (-4.85, -1.35),    # 10 front of velvet showcase island
    (-6.60, 1.38),     # 11 NW corner waypoint clear of velvet showcase island
]
LINKS = '1-2,2-3,3-4,4-5,3-6,2-6,3-7,7-11,11-8,8-9,9-10,10-2,4-7'
# Exits along the public sidewalk past both building corners (completely hidden from inside the room!)
EXITS = [(-12.5, -12.8), (10.5, -12.8)]
SPOTS = [(6, 0), (5, 90), (7, 90), (8, 180), (10, 90)]

ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360

def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))

box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, Y1, C_FRONT + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.TrophiesLV]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.TrophiesLV]
Center=%s
Radius=50
PickRadius=35
Max=2
Interval=18,42
Clerk=228, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=6, %.0f
''' % (box, ANGLE % 360, node(-2.7, -0.2), *local(*CLERK, F + 1.0), turn(180), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(0))

# Engraver working at the dusty pantograph machine + one browsing regular inspecting the velvet island
CROWD = [
    (234, ENGRAVER, 65, 'BD_FIRE, wash_up'),
    (216, (-3.45, 0.10), 180, 'COP_AMBIENT, Copbrowse_loop'),
]
p.ini += '\n[Crowd.TrophiesLV]\nRadius=50\nCenter=%s\n' % node(-2.7, -0.2) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(DOOR_C, -4.5, GROUND + 0.4)
# Clear door opening placed at the exact plane of the original recessed painted door (y=-2.617, inset 3 cm inside leaf for overlap!)
p.opening((DOOR_X0 + 0.03, -2.617, F), (DOOR_X1 - 0.03, -2.56, DOOR_TOP - 0.03), axis=1)
# Glass transom & flanking sidelights declared as real see-through openings
p.opening((DOOR_RAW[0] + 0.04, OUTER_FRONT, DOOR_TOP + 0.06), (DOOR_RAW[1] - 0.04, Y0, DOOR_RAW[3] - 0.05), axis=1)
p.opening((DOOR_RAW[0] + 0.03, OUTER_FRONT, F + 0.62), (DOOR_X0 - 0.04, Y0, DOOR_TOP - 0.03), axis=1)
p.opening((DOOR_X1 + 0.04, OUTER_FRONT, F + 0.62), (DOOR_RAW[1] - 0.03, Y0, DOOR_TOP - 0.03), axis=1)
# Main industrial storefront window
p.opening((WIN_RAW[0], OUTER_FRONT, WIN_RAW[2]), (WIN_RAW[1], Y0, WIN_RAW[3]), axis=1)

p.explain('the opening at -3.2 ends 25.8 cm from the outer wall',
          'vgnlowbuild12 has a 25.8 cm recessed doorway reveal (painted door at y=-2.617, outer stucco wall at y=-2.875); the portal door sits inside that reveal flanked by solid walnut sidelights filling the full 1.78 m width')

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (DOOR_C, -1.75),
    'window display': (-5.95, -1.35),
    'velvet showcase': (-4.85, -1.15),
    'counter pay': PAY,
    'behind counter': CLERK,
    'plaque wall': (-2.72, 1.35),
    'mistakes wall': (-1.04, 1.35),
    'back trophy shelves': (-5.58, 1.38),
    'west trophy shelves': (-6.60, 0.12),
    'engraving bench': ENGRAVER,
    'ribbon rack': (1.00, -1.45),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_C, -1.75, F + 1.62), (-2.6, 0.4, F + 1.62), (-1.5, 1.3, F + 1.62),
    (-5.2, 1.35, F + 1.62), (-6.6, -0.2, F + 1.62), (-5.0, -1.3, F + 1.62),
    (0.25, -0.35, F + 1.62), (0.65, 1.2, F + 1.62), (0.95, -1.5, F + 1.62),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-0.4, -22.2, -0.1), (-0.8, -4.5, -0.1), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-2.75, -0.05, 13.5), (-2.75, -0.01, F), (1280, 800), 54, cut=B.position[2] + 0.72)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-2.85, -2.35, F + 1.62), (-1.60, 2.05, F + 1.38), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-6.70, -1.85, F + 1.65), (1.40, 1.45, F + 1.15), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    close_engr = look((-0.65, 0.35, F + 1.55), (1.40, 1.75, F + 1.05), (1280, 800), 70)
    close_engr.save(os.path.join(folder, 'engraving.png'))
    close_joke = look((-1.85, -0.15, F + 1.62), (-1.45, 2.55, F + 1.75), (1280, 800), 68)
    close_joke.save(os.path.join(folder, 'plaques.png'))
    close_rib = look((-0.10, -1.45, F + 1.55), (2.25, -1.45, F + 1.35), (1280, 800), 66)
    close_rib.save(os.path.join(folder, 'ribbons.png'))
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
