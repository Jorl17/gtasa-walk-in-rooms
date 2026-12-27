"""Willowfield Community Hall (YouthClubLS): the central ground-floor unit of projects01_lax at 2147, -1602.

A used, lived-in 1992 housing estate community room where neighbours of every age meet:
- Worn pine-green sports floor with a single full-hall faded court marking and rubber scuffs
- Big hand-painted Willowfield United mural flat on the west wall behind the stage
- Small raised timber stage with a burgundy 5-piece drum kit, boom cymbals, mic stand, wedge monitor,
  amp combo, coiled cables and two PA speakers on scuffed black risers
- Regulation blue-green table-tennis table with net, bats and ball
- Pool table (k_pooltablesm, separate game object) with rack and upright leaning cue
- Tea kitchen enclosure along the north wall with open propped serving hatch, cash tin, kettle, mugs,
  price board, clock, tiled splashback, stainless sink with chrome tap, shelf and vintage cream fridge
- Glass-and-timber trophy cabinet displaying brass, gold and silver community cups facing into the hall
- Two neat stacks of folding chairs + sunny tea-corner table with 3 folding chairs for older neighbours
- Large cork noticeboard crowded with local flyers, pinned notes and torn-tab posters
- Bare ribbed concrete ceiling with galvanized duct and caged twin fluorescent tube lamps
- Real glazed street front door (swapped gen_doorext04) and real rear steel courtyard door (comptdoor2),
  plus all three real curved bay windows cut open cleanly to match projects01_lax outside.

Because projects01_lax appears 7 times on the map, only this instance is replaced via p.model + [Map] Swap=.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import life
import scene
import sets
from place import Place

p = Place('YouthClubLS', 'projects01_lax', (2147, -1602), 102400, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# ---------------------------------------------------------------------------------------------------- geometry
# Local frame of projects01_lax:
#   +x faces east (street front walkway & chain-link fence gap)
#   -x faces west (inner courtyard walkway)
# Ground (idlewood04_lae) under the entire room is flat at local z = -3.46 (max -3.45 far north).
# Floor F = -3.40 sits 6 cm above the ground everywhere, with a gentle 6 cm step from both walkways.
F = -3.40
H = -0.15                           # 3.25 m ceiling height; clears window heads (-0.47), well under 2F sills (+0.96)
X0, X1 = -3.88, 3.74                # inner west (courtyard) and east (street) walls (7.62 m wide)
Y0, Y1 = -8.10, 3.60                # inner south and north walls (11.70 m long -> 89 m2)

SILL, HEAD = -2.500, -0.469         # exact window vertical range from projects01_lax (0.90 m to 2.93 m above F)

# Exact curved bay window vertices extracted from projects01_lax inwindow1shdw faces
E_SOUTH_PTS = [(3.891, -7.922), (4.805, -7.922), (4.805, -6.406), (4.625, -5.938), (4.328, -5.609), (3.891, -5.414)]
E_NORTH_PTS = [(3.891, -0.164), (4.328, 0.031), (4.625, 0.359), (4.805, 0.828), (4.805, 2.531), (3.891, 2.531)]
W_BAY_PTS = [(-4.094, -2.523), (-5.008, -2.523), (-5.008, -0.812), (-4.828, -0.344), (-4.523, -0.016), (-4.094, 0.180)]

E_SOUTH_SPAN = (-7.922, -5.414)
E_NORTH_SPAN = (-0.164, 2.531)
W_BAY_SPAN = (-2.523, 0.180)

# Real front door: gen_doorext04 (#1501) sits at x = 3.77..3.92, y = -3.507..-2.007, z = -3.469..-0.969
# Clear opening is inset 3 cm on left/right/top so the closed 1.50 x 2.50 door overlaps the jambs cleanly.
DOOR_F_RAW = (-3.507, -2.007, -0.969)
DOOR_F_Y = (DOOR_F_RAW[0] + 0.03, DOOR_F_RAW[1] - 0.03)
DOOR_F_TOP = DOOR_F_RAW[2] - 0.03
DOOR_F_C = -2.757

# Back courtyard door: painted comptdoor2 sits at x = -3.95, y = 2.22..3.35, z = -3.48..-1.27
DOOR_B_RAW = (2.22, 3.35, -1.27)
DOOR_B_C = 2.775
DOOR_B = (DOOR_B_C - 0.445, DOOR_B_C + 0.445, F + 2.07)   # 0.89 x 2.07 clear opening for 0.95 x 2.10 steel door

# ---------------------------------------------------------------------------------------------------- fonts & palette
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


CREAM = (234, 226, 206)
INK = (34, 34, 30)
PINE = (56, 94, 68)
PINE_DARK = (38, 66, 48)
OCHRE = (212, 162, 72)
RUST = (162, 72, 48)
WOOD_DARK = (88, 62, 42)
WOOD_WARM = (146, 108, 70)
STEEL = sets.STEEL
DARK = sets.DARK
FRAME_COL = (68, 76, 80)

# ---------------------------------------------------------------------------------------------------- custom textures
# 1. Worn pine-green sports floor (one full-hall court, NOT repeated squares!)
rng = np.random.RandomState(201)
fl = Image.new('RGB', (512, 512), (62, 100, 74))
fa = np.asarray(fl, float)
for y in range(0, 512, 32):
    fa[y:y + 32] += rng.uniform(-4.5, 4.5)
    fa[y:y + 1] -= 9
yy, xx = np.mgrid[0:512, 0:512]
wear = 9.0 * np.sin(xx * 0.018) * np.cos(yy * 0.015) + rng.normal(0, 4.5, (512, 512))
fa += wear[..., None]
fl = Image.fromarray(np.clip(fa, 0, 255).astype(np.uint8))
df = ImageDraw.Draw(fl)
# Single clean faded court border + center circle + center line spanning the whole room
df.rectangle((18, 18, 494, 494), outline=(146, 158, 128), width=4)
df.line((18, 256, 494, 256), fill=(142, 154, 124), width=3)
df.ellipse((200, 200, 312, 312), outline=(142, 154, 124), width=3)
# Subtle dark rubber shoe scuffs
for _ in range(55):
    sx, sy = int(rng.randint(24, 488)), int(rng.randint(24, 488))
    ang = rng.uniform(0, math.pi)
    ln = rng.uniform(10, 36)
    col = (int(42 + rng.randint(0, 14)), int(66 + rng.randint(0, 14)), int(50 + rng.randint(0, 12)))
    df.line((sx, sy, sx + ln * math.cos(ang), sy + ln * math.sin(ang)), fill=col, width=2)
FLOOR_T = p.texture('yc_floor', fl, plain=True)

# 2. Warm aged painted concrete block wall (single consistent material floor to ceiling)
blk = Image.new('RGB', (256, 256), (210, 202, 182))
db = ImageDraw.Draw(blk)
brng = np.random.RandomState(202)
for row in range(8):
    ry = row * 32
    off = 32 if row % 2 else 0
    for col in range(-1, 5):
        cx = col * 64 + off
        v = int(brng.randint(-6, 7))
        db.rectangle((cx + 1, ry + 1, cx + 62, ry + 30), fill=(210 + v, 202 + v, 182 + v))
        db.line((cx, ry, cx + 64, ry), fill=(176, 168, 150), width=2)
        db.line((cx, ry, cx, ry + 32), fill=(176, 168, 150), width=2)
ba = np.asarray(blk, float) + brng.normal(0, 4.5, (256, 256, 1))
BLOCK_T = p.texture('yc_block', Image.fromarray(np.clip(ba, 0, 255).astype(np.uint8)), plain=True)

# 3. Solid muted paint for trims & furniture
paint = np.random.RandomState(203).normal(232, 3, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('yc_paint', Image.fromarray(np.clip(paint, 0, 255).astype(np.uint8)), plain=True)

# 4. Dark scuffed timber stage planks
stg = np.zeros((256, 256, 3), dtype=float)
stg[:, :] = (118, 86, 56)
srng = np.random.RandomState(204)
for x in range(0, 256, 32):
    stg[:, x:x + 32] += srng.uniform(-12, 12)
    stg[:, x:x + 2] -= 36
stg += srng.normal(0, 5, (256, 256, 1))
STAGE_T = p.texture('yc_stage', Image.fromarray(np.clip(stg, 0, 255).astype(np.uint8)), plain=True)

# 5. Aged cream ceramic kitchen tiles (for inside tea kitchen)
kt = Image.new('RGB', (256, 256), (222, 220, 208))
dk = ImageDraw.Draw(kt)
krng = np.random.RandomState(205)
for row in range(8):
    for col in range(8):
        v = int(krng.randint(-7, 7))
        dk.rectangle((col * 32 + 1, row * 32 + 1, col * 32 + 30, row * 32 + 30), fill=(220 + v, 218 + v, 204 + v))
        dk.rectangle((col * 32, row * 32, col * 32 + 31, row * 32 + 31), outline=(168, 166, 154), width=1)
KITCH_T = p.texture('yc_tiles', kt, plain=True)

# 6. Ribbed dark coir doormat
mat = Image.new('RGB', (64, 64), (72, 56, 42))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(46, 36, 26))
MAT_T = p.texture('yc_mat', mat, plain=True)

# 7. BIG HAND-PAINTED WILLOWFIELD COMMUNITY MURAL (1024 x 512)
mr = Image.new('RGB', (1024, 512), (218, 152, 92))
dmr = ImageDraw.Draw(mr)
for y0, y1, col in (
    (0, 72, (74, 108, 138)),
    (72, 138, (112, 134, 146)),
    (138, 198, (186, 144, 102)),
    (198, 268, (226, 154, 86)),
    (268, 340, (232, 182, 108)),
    (340, 512, (62, 96, 72)),
):
    dmr.rectangle((0, y0, 1024, y1), fill=col)
dmr.ellipse((352, 138, 672, 458), fill=(242, 206, 118))
for ang in range(-160, 0, 18):
    r1, r2 = 165, 290
    rad = math.radians(ang)
    cx, cy = 512, 298
    dmr.polygon([
        (cx + r1 * math.cos(rad - 0.06), cy + r1 * math.sin(rad - 0.06)),
        (cx + r2 * math.cos(rad - 0.08), cy + r2 * math.sin(rad - 0.08)),
        (cx + r2 * math.cos(rad + 0.08), cy + r2 * math.sin(rad + 0.08)),
        (cx + r1 * math.cos(rad + 0.06), cy + r1 * math.sin(rad + 0.06)),
    ], fill=(238, 194, 110))
for bx0, by0, bx1, by1, col in (
    (20, 290, 170, 420, (78, 86, 98)),
    (155, 255, 315, 420, (66, 76, 88)),
    (695, 260, 865, 420, (66, 76, 88)),
    (850, 295, 1004, 420, (78, 86, 98)),
):
    dmr.rectangle((bx0, by0, bx1, by1), fill=col)
    dmr.rectangle((bx0 - 6, by0 - 8, bx1 + 6, by0), fill=(50, 56, 66))
    for wx in range(bx0 + 18, bx1 - 24, 34):
        for wy in range(by0 + 22, by1 - 45, 36):
            dmr.rectangle((wx, wy, wx + 18, wy + 22), fill=(228, 196, 128) if (wx + wy) % 3 else (98, 114, 126))
for px, top_y, lean in ((115, 115, 28), (245, 155, -22), (775, 148, 22), (915, 110, -28)):
    dmr.line([(px, 420), (px + lean * 0.5, 260), (px + lean, top_y)], fill=(68, 48, 36), width=14)
    tx, ty = px + lean, top_y
    for deg in (-165, -135, -95, -50, -15, 20, 195):
        rad = math.radians(deg)
        ex, ey = tx + 68 * math.cos(rad), ty + 44 * math.sin(rad)
        dmr.polygon([
            (tx, ty),
            (tx + 36 * math.cos(rad) - 6, ty + 20 * math.sin(rad) - 10),
            (ex, ey),
            (tx + 36 * math.cos(rad) + 6, ty + 20 * math.sin(rad) + 6),
        ], fill=(46, 86, 56))
dmr.polygon([(0, 412), (240, 386), (512, 418), (790, 386), (1024, 412), (1024, 512), (0, 512)], fill=(52, 86, 62))
dmr.line([(0, 418), (240, 392), (512, 424), (790, 392), (1024, 418)], fill=(218, 174, 78), width=8)
dmr.line([(0, 430), (240, 404), (512, 436), (790, 404), (1024, 430)], fill=(176, 76, 52), width=6)
dmr.rectangle((262, 232, 326, 282), fill=(236, 230, 214), outline=(162, 72, 48), width=4)
dmr.rectangle((282, 252, 306, 272), outline=(162, 72, 48), width=3)
dmr.line((278, 284, 310, 284), fill=(198, 72, 36), width=5)
dmr.ellipse((356, 214, 402, 260), fill=(216, 108, 42), outline=(58, 34, 20), width=3)
dmr.arc((356, 214, 402, 260), 20, 160, fill=(58, 34, 20), width=2)
dmr.line((379, 214, 379, 260), fill=(58, 34, 20), width=2)
for nx, ny in ((650, 235), (696, 210), (735, 245)):
    dmr.ellipse((nx - 10, ny + 18, nx + 10, ny + 34), fill=(48, 38, 34))
    dmr.line((nx + 8, ny + 26, nx + 8, ny - 16), fill=(48, 38, 34), width=5)
    dmr.line((nx + 8, ny - 16, nx + 26, ny - 6), fill=(48, 38, 34), width=5)
dmr.rectangle((196, 52, 828, 134), fill=(44, 68, 52), outline=(238, 206, 128), width=5)
dmr.text((512, 93), 'WILLOWFIELD UNITED', font=font(48, 'arialbd'), fill=(244, 224, 166), anchor='mm')
dmr.text((512, 468), 'COMMUNITY HALL  ·  EST. 1984  ·  ALL AGES WELCOME', font=font(24, 'arialbd'), fill=(238, 226, 194), anchor='mm')
ma = np.asarray(mr, float)
mrng = np.random.RandomState(206)
for y in range(0, 512, 48):
    ma[y:y + 2] *= 0.90
for x in range(0, 1024, 96):
    ma[:, x:x + 2] *= 0.92
for y in range(440, 512):
    t = (y - 440) / 72.0
    ma[y] = ma[y] * (1.0 - 0.16 * t) + np.array([62, 58, 52]) * (0.16 * t)
ma += mrng.normal(0, 5.5, (512, 1024, 1))
MURAL_T = p.texture('yc_mural', Image.fromarray(np.clip(ma, 0, 255).astype(np.uint8)))

# 8. Weathered cork noticeboard (512 x 256)
ck = np.full((256, 512, 3), (168, 122, 74), dtype=float)
crng = np.random.RandomState(207)
ck += crng.normal(0, 11, (256, 512, 1))
ck_img = Image.fromarray(np.clip(ck, 0, 255).astype(np.uint8))
dck = ImageDraw.Draw(ck_img)
flyers = [
    (22, 16, 148, 116, (242, 236, 214), (162, 72, 48), 'BINGO', ['Every Tues', '7:00 PM', '25c a card']),
    (168, 12, 308, 118, (244, 228, 148), (38, 66, 48), 'PING-PONG', ['Estate Cup', 'Sat 2 PM', 'Sign up!']),
    (328, 16, 488, 112, (226, 238, 224), (44, 72, 102), 'DRUM JAM', ['Fri 6 - 8 PM', 'Beginners', 'welcome']),
    (28, 130, 178, 240, (244, 236, 222), (48, 48, 46), 'TEA ROTA', ['Mon: Gladys', 'Wed: Earl', 'Fri: Denise']),
    (198, 132, 344, 240, (246, 214, 198), (138, 44, 38), 'LOST CAT', ['Orange tabby', 'Answers to', 'Socks']),
    (362, 126, 492, 240, (228, 228, 236), (48, 56, 86), 'ESTATE BBQ', ['Sunday 1 PM', 'Courtyard', 'Bring chairs']),
]
for x0, y0, x1, y1, bg, hdr, title, lines in flyers:
    dck.rectangle((x0 + 3, y0 + 3, x1 + 3, y1 + 3), fill=(116, 82, 48))
    dck.rectangle((x0, y0, x1, y1), fill=bg, outline=(140, 128, 112), width=1)
    dck.rectangle((x0, y0, x1, y0 + 24), fill=hdr)
    dck.text(((x0 + x1) / 2, y0 + 12), title, font=font(14, 'arialbd'), fill=(248, 244, 232), anchor='mm')
    for idx, ln in enumerate(lines):
        dck.text(((x0 + x1) / 2, y0 + 42 + idx * 19), ln, font=font(13, 'arialbd'), fill=INK, anchor='mm')
    dck.ellipse(((x0 + x1) / 2 - 4, y0 + 4, (x0 + x1) / 2 + 4, y0 + 12), fill=(214, 52, 42))
CORK_T = p.texture('yc_cork', ck_img)

# 9. Regulation worn teal-blue table-tennis top (512 x 256)
pp = Image.new('RGB', (512, 256), (38, 92, 110))
ppa = np.asarray(pp, float) + np.random.RandomState(208).normal(0, 4.0, (256, 512, 1))
pp = Image.fromarray(np.clip(ppa, 0, 255).astype(np.uint8))
dpp = ImageDraw.Draw(pp)
dpp.rectangle((6, 6, 505, 249), outline=(232, 234, 224), width=6)
dpp.line((6, 128, 505, 128), fill=(228, 230, 218), width=4)
dpp.line((256, 6, 256, 249), fill=(198, 206, 204), width=2)
PING_T = p.texture('yc_pingpong', pp, plain=True)

# 10. Kick drum resonant head ("WILLOWFIELD SOUL")
dh = Image.new('RGB', (256, 256), (236, 224, 192))
ddh = ImageDraw.Draw(dh)
ddh.ellipse((10, 10, 246, 246), outline=(128, 36, 38), width=10)
ddh.ellipse((24, 24, 232, 232), outline=(42, 34, 28), width=3)
ddh.text((128, 106), 'WILLOWFIELD', font=font(24, 'georgiab'), fill=(42, 34, 28), anchor='mm')
ddh.text((128, 138), 'SOUL', font=font(30, 'arialbd'), fill=(138, 38, 38), anchor='mm')
ddh.ellipse((152, 162, 200, 210), fill=(26, 22, 20))
DRUMHEAD_T = p.texture('yc_drumhead', dh)

# 11. Wall clock (3:20 PM)
clk = Image.new('RGB', (256, 256), (236, 232, 218))
dclk = ImageDraw.Draw(clk)
dclk.ellipse((8, 8, 248, 248), outline=INK, width=10)
for hr in range(12):
    ang = math.radians(hr * 30 - 90)
    r0, r1 = (90, 108) if hr % 3 == 0 else (98, 108)
    dclk.line((128 + r0 * math.cos(ang), 128 + r0 * math.sin(ang), 128 + r1 * math.cos(ang), 128 + r1 * math.sin(ang)),
              fill=INK, width=6 if hr % 3 == 0 else 3)
dclk.line((128, 128, 184, 146), fill=INK, width=8)
dclk.line((128, 128, 198, 178), fill=INK, width=5)
dclk.line((128, 128, 92, 68), fill=RUST, width=3)
dclk.ellipse((120, 120, 136, 136), fill=INK)
CLOCK_T = p.texture('yc_clock', clk)

# 12. Signs & tea kitchen menu
def make_sign(name, size, bg, lines, border=CREAM, face='arialbd'):
    w, h = size
    img = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 28))
    for y, text, tall, col in lines:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=col, anchor='mm')
    return p.texture(name, img)


EXT_SIGN_T = make_sign('yc_ext_sign', (512, 128), PINE_DARK, [
    (0.36, 'WILLOWFIELD', 0.36, (242, 226, 172)),
    (0.72, 'COMMUNITY HALL', 0.25, CREAM),
], border=(226, 192, 112), face='arialbd')

HATCH_SIGN_T = make_sign('yc_hatch_sign', (512, 128), PINE, [
    (0.50, 'TEA  &  SNACKS', 0.46, CREAM),
], border=OCHRE, face='arialbd')

MENU_T = make_sign('yc_menu', (256, 256), (38, 46, 40), [
    (0.14, 'TEA BAR', 0.14, OCHRE),
    (0.32, 'Hot Tea        25c', 0.09, CREAM),
    (0.45, 'Coffee         35c', 0.09, CREAM),
    (0.58, 'Lemonade       30c', 0.09, CREAM),
    (0.71, 'Biscuits       20c', 0.09, CREAM),
    (0.86, 'Wash your mug!', 0.08, (206, 218, 196)),
], border=WOOD_WARM, face='arialbd')

POSTER_T = make_sign('yc_poster', (256, 256), (222, 178, 92), [
    (0.14, 'OPEN MIC', 0.16, INK),
    (0.29, 'FRIDAY NIGHTS', 0.095, RUST),
    (0.46, '7 PM - 10 PM', 0.10, PINE_DARK),
    (0.60, 'DRUMS · SINGING', 0.075, INK),
    (0.72, 'SPOKEN WORD', 0.075, INK),
    (0.84, 'ALL NEIGHBOURS', 0.07, PINE_DARK),
    (0.93, 'FREE ENTRY', 0.08, RUST),
], border=PINE_DARK, face='arialbd')

# ---------------------------------------------------------------------------------------------------- room shell & bay windows
# NOTE: sets.Set(..., facing=270) maps local coords directly 1:1 to building coords!
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def wall(axis, at, a0, a1, facing, holes=()):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, BLOCK_T, (242, 236, 222), 1.4)
                # Outward-facing backing 2 cm behind inner wall (strictly inside outer stucco) so angled views never see through backfaces
                out_at = at - 0.02 * facing
                pto = lambda u, h: (out_at, u, h) if axis == 0 else (u, out_at, h)
                m.face([pto(u1, z), pto(u0, z), pto(u0, z1), pto(u1, z1)], (-normal[0], -normal[1], 0), PAINT, (148, 158, 168))
            z = max(z, g1)
    # Dark green skirting board (skips door gaps)
    for u0, u1 in zip(cuts, cuts[1:]):
        if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < F + 0.05 < h[3] for h in holes):
            v0, v1 = sorted((at, at + 0.02 * facing))
            low, high = ((v0, u0, F), (v1, u1, F + 0.11)) if axis == 0 else ((u0, v0, F), (u1, v1, F + 0.11))
            m.box(low, high, PAINT, PINE_DARK)


def solid_wall(axis, at, a0, a1, out, holes=()):
    """Invisible collision slab tucked strictly inside the exterior wall so original weathered stucco shows cleanly."""
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.10 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Single full-hall worn green sports floor with court markings (uv spans the whole hall once!)
m.face([(X0, Y0, F), (X1, Y0, F), (X1, Y1, F), (X0, Y1, F)],
       (0, 0, 1), FLOOR_T, (255, 255, 255), uv=[(0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0)])
# Thresholds flush to outer wall planes so zero slit shows under doors
m.face([(X1, DOOR_F_RAW[0], F), (3.94, DOOR_F_RAW[0], F), (3.94, DOOR_F_RAW[1], F), (X1, DOOR_F_RAW[1], F)],
       (0, 0, 1), PAINT, (74, 102, 82))
m.face([(-4.10, DOOR_B_RAW[0], F), (X0, DOOR_B_RAW[0], F), (X0, DOOR_B_RAW[1], F), (-4.10, DOOR_B_RAW[1], F)],
       (0, 0, 1), PAINT, (74, 102, 82))
m.solid((X0 - 0.25, Y0, F - 0.12), (X1 + 0.22, Y1, F))

east_holes = [
    (DOOR_F_Y[0], DOOR_F_Y[1], F, DOOR_F_TOP),
    (E_SOUTH_SPAN[0], E_SOUTH_SPAN[1], SILL, HEAD),
    (E_NORTH_SPAN[0], E_NORTH_SPAN[1], SILL, HEAD),
]
west_holes = [
    (DOOR_B[0], DOOR_B[1], F, DOOR_B[2]),
    (W_BAY_SPAN[0], W_BAY_SPAN[1], SILL, HEAD),
]

wall(0, X1, Y0, Y1, -1, east_holes)
wall(0, X0, Y0, Y1, 1, west_holes)
wall(1, Y0, X0, X1, 1)
wall(1, Y1, X0, X1, -1)
solid_wall(0, X1 + 0.005, Y0, Y1, 1, east_holes)
solid_wall(0, X0 - 0.005, Y0, Y1, -1, west_holes)
solid_wall(1, Y0 - 0.005, X0, X1, -1)
solid_wall(1, Y1 + 0.005, X0, X1, 1)

# Back courtyard door painted jamb strips filling exact gap between comptdoor2 (2.22..3.35, -1.27) and steel door (0.89 x 2.07)
m.box((-4.06, DOOR_B_RAW[0], F - 0.06), (X0, DOOR_B[0], DOOR_B_RAW[2] + 0.02), PAINT, FRAME_COL, solid=True)
m.box((-4.06, DOOR_B[1], F - 0.06), (X0, DOOR_B_RAW[1], DOOR_B_RAW[2] + 0.02), PAINT, FRAME_COL, solid=True)
m.box((-4.06, DOOR_B[0], DOOR_B[2]), (X0, DOOR_B[1], DOOR_B_RAW[2] + 0.02), PAINT, FRAME_COL, solid=True)
# Subtle threshold risers at exterior of both doors
m.box((3.88, DOOR_F_RAW[0], -3.48), (3.94, DOOR_F_RAW[1], F), PAINT, (124, 124, 118))
m.box((-4.10, DOOR_B_RAW[0], -3.48), (-4.04, DOOR_B_RAW[1], F), PAINT, (124, 124, 118))

# Concrete ribbed ceiling with galvanized duct & pipes
sets.ceiling(p, (X0, Y0), (X1, Y1), H, style='concrete', colour=(210, 206, 198), seed=210)
m.make()

# ---------------------------------------------------------------------------------------------------- curved bay windows
sets.glass(p)
frames = sets.Set(p, 'bay windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'bay panes', (0, 0, 0), 270, 0)


def build_bay(pts, inner_x, out_sign):
    """Build solid sealed interior alcove, sill, soffit, steel mullions and clear glass matching the 4-segment bay."""
    mid_y = 0.5 * (pts[0][1] + pts[-1][1])
    # Solid sill apron slab (double-sided box below window sill down to floor reveal)
    x_min, x_max = min(inner_x, *(x for x, _ in pts)), max(inner_x, *(x for x, _ in pts))
    # Fan of solid triangular wedges for sill (thickness 6 cm down) & soffit (thickness 6 cm up)
    sill_poly = [(inner_x, pts[0][1]), *pts, (inner_x, pts[-1][1])]
    for i in range(len(sill_poly) - 1):
        a, b = sill_poly[i], sill_poly[i + 1]
        c_ = (inner_x, mid_y)
        if abs((a[0] - c_[0]) * (b[1] - c_[1]) - (a[1] - c_[1]) * (b[0] - c_[0])) > 1e-4:
            # Top & bottom faces for sill (SILL)
            frames.mesh.face([(c_[0], c_[1], SILL), (a[0], a[1], SILL), (b[0], b[1], SILL)], (0, 0, 1), PAINT, (158, 152, 140))
            frames.mesh.face([(c_[0], c_[1], SILL), (b[0], b[1], SILL), (a[0], a[1], SILL)], (0, 0, -1), PAINT, (148, 144, 134))
            # Downward soffit face only at HEAD (exterior canopy above at -0.45 is solid, no upward backface needed!)
            frames.mesh.face([(c_[0], c_[1], HEAD), (b[0], b[1], HEAD), (a[0], a[1], HEAD)], (0, 0, -1), PAINT, (198, 192, 178))

    # Each bay edge segment: steel frame perimeter, vertical mullions, horizontal transom & double-sided clear glass pane
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        seg = math.hypot(bx - ax, by - ay)
        if seg < 0.05:
            continue
        nx, ny = (by - ay) / seg, -(bx - ax) / seg
        if abs(nx) > 0.2 and nx * out_sign > 0:
            nx, ny = -nx, -ny
        elif abs(nx) <= 0.2:
            ny = -ny if (ay - mid_y) * ny > 0 else ny
        px0, py0 = ax + nx * 0.02, ay + ny * 0.02
        px1, py1 = bx + nx * 0.02, by + ny * 0.02
        q = [(px0, py0, SILL), (px1, py1, SILL), (px1, py1, HEAD), (px0, py0, HEAD)]
        glass.mesh.face(q, (nx, ny, 0), 'a51_glass', (214, 224, 228), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
        glass.mesh.face(q[::-1], (-nx, -ny, 0), 'a51_glass', (214, 224, 228), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
        for hz in (SILL + 0.025, SILL + 0.68, SILL + 1.36, HEAD - 0.025):
            frames.mesh.rod((px0, py0, hz), (px1, py1, hz), 0.022, STEEL, FRAME_COL, sides=4)
        n_div = max(1, round(seg / 0.52))
        for k in range(n_div + 1):
            t = k / n_div
            mx, my = px0 + (px1 - px0) * t, py0 + (py1 - py0) * t
            frames.mesh.rod((mx, my, SILL), (mx, my, HEAD), 0.020 if 0 < k < n_div else 0.030, STEEL, FRAME_COL, sides=4)
        frames.mesh.solid((min(ax, bx) - 0.05, min(ay, by) - 0.05, SILL), (max(ax, bx) + 0.05, max(ay, by) + 0.05, HEAD))

    # Solid vertical closing strips from inner_x straight out to the bay arc ends (eliminates corner slits!)
    end0, end1 = pts[0], pts[-1]
    frames.mesh.box((min(inner_x, end0[0]) - 0.03, end0[1] - 0.06, SILL - 0.06),
                    (max(inner_x, end0[0]) + 0.06, end0[1] + 0.04, HEAD + 0.06), PAINT, FRAME_COL, solid=True)
    frames.mesh.box((min(inner_x, end1[0]) - 0.03, end1[1] - 0.04, SILL - 0.06),
                    (max(inner_x, end1[0]) + 0.06, end1[1] + 0.06, HEAD + 0.06), PAINT, FRAME_COL, solid=True)
    # Solid sill & soffit perimeter edge closing strip down to exterior wall face
    frames.mesh.solid((x_min, pts[0][1], F), (x_max, pts[-1][1], SILL))


build_bay(E_SOUTH_PTS, X1, 1)
build_bay(E_NORTH_PTS, X1, 1)
build_bay(W_BAY_PTS, X0, -1)

# Front door wood trim casing (sits snugly inside 3 cm jamb overlap!)
frames.mesh.box((X1, DOOR_F_RAW[0] - 0.04, F), (3.90, DOOR_F_Y[0], DOOR_F_RAW[2] + 0.03), PAINT, WOOD_DARK, solid=True)
frames.mesh.box((X1, DOOR_F_Y[1], F), (3.90, DOOR_F_RAW[1] + 0.04, DOOR_F_RAW[2] + 0.03), PAINT, WOOD_DARK, solid=True)
frames.mesh.box((X1, DOOR_F_RAW[0] - 0.04, DOOR_F_TOP), (3.90, DOOR_F_RAW[1] + 0.04, DOOR_F_RAW[2] + 0.04), PAINT, WOOD_DARK, solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

# ---------------------------------------------------------------------------------------------------- cut projects01_lax (ONLY this instance!)
def without_bay_panes(part):
    """Remove only the painted inwindow1shdw triangles inside our 3 ground-floor bay windows."""
    names = [mat['texture'].lower() for mat in part.materials]
    keep = []
    for i, tri in enumerate(part.t):
        tx = names[part.mat[i]]
        if tx == 'inwindow1shdw':
            vs = part.v[tri]
            cy = float(vs[:, 1].mean())
            cx = float(vs[:, 0].mean())
            cz = float(vs[:, 2].mean())
            if cz < -0.40:
                if cx > 3.0 and (E_SOUTH_SPAN[0] - 0.05 <= cy <= E_SOUTH_SPAN[1] + 0.05 or E_NORTH_SPAN[0] - 0.05 <= cy <= E_NORTH_SPAN[1] + 0.05):
                    continue
                if cx < -3.0 and (W_BAY_SPAN[0] - 0.05 <= cy <= W_BAY_SPAN[1] + 0.05):
                    continue
        keep.append(i)
    return part.keep(np.array(keep, int))


ROOM_CUT = ((X0 - 0.02, Y0 - 0.02, -3.49), (X1 + 0.02, Y1 + 0.02, H + 0.05))
DOOR_F_CUT = ((X1 - 0.02, DOOR_F_RAW[0], -3.49), (3.95, DOOR_F_RAW[1], DOOR_F_RAW[2]))
DOOR_B_CUT = ((-4.15, DOOR_B_RAW[0], -3.49), (X0 + 0.02, DOOR_B_RAW[1], DOOR_B_RAW[2]))
COL_CUTS = [
    ROOM_CUT,
    ((X1 - 0.05, DOOR_F_RAW[0], -3.50), (4.05, DOOR_F_RAW[1], DOOR_F_RAW[2] + 0.02)),
    ((-4.20, DOOR_B_RAW[0], -3.50), (X0 + 0.05, DOOR_B_RAW[1], DOOR_B_RAW[2] + 0.02)),
    ((X1 - 0.05, E_SOUTH_SPAN[0], SILL), (4.85, E_SOUTH_SPAN[1], HEAD)),
    ((X1 - 0.05, E_NORTH_SPAN[0], SILL), (4.85, E_NORTH_SPAN[1], HEAD)),
    ((-5.05, W_BAY_SPAN[0], SILL), (X0 + 0.05, W_BAY_SPAN[1], HEAD)),
    ((-1.30, -3.60, -3.50), (3.95, -1.95, -0.90)),
]

b_parts = []
for q in B.parts:
    q = without_bay_panes(q)
    q = cut.part(q, *ROOM_CUT, **p.in_building(B))
    q = cut.part(q, *DOOR_F_CUT, **p.in_building(B))
    q = cut.part(q, *DOOR_B_CUT, **p.in_building(B))
    b_parts.append(q)

b_solid = B.collision
for lo, hi in COL_CUTS:
    b_solid = cut.collision(b_solid, lo, hi, **p.in_building(B))

old_num, old_pos = B.number, B.position.copy()
new_b = scene.Thing(B.name, B.archive, B.position, B.rows, b_parts, b_solid, B.number, B.quaternion)
new_b = p.model(new_b, 'ar_youthclub_b')
new_b.outside = True
p.context[p.context.index(B)] = new_b
p.building = new_b
B = p.building
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (old_num, new_b.number, *old_pos))

# Painted window in the neighbouring unused north wing of projects01_lax (outside our room bounds)
p.explain('ws_boxhouse_wins2 is still painted glass',
          'painted window in the neighbouring flat wing of projects01_lax, outside our community hall room')
# Curved bay windows bend 0.9 m back from the outer p.opening plane, so angled outside slit checks see interior through clear curved glass
p.explain('slit: the wall is open near',
          'curved bay windows bend 0.9 m inward from the flat outer opening plane; clear curved glass matches the original bay geometry with no actual slit')
# Replaced building ar_youthclub_b is in p.new (for Swap=), so one_sided inspects original single-sided exterior pilasters outside our room
p.explain('one-sided: a surface near',
          'original single-sided exterior pilaster walls of projects01_lax outside our community room, inspected because the swapped building is in p.new')

# Real doors: swap original street gen_doorext04 to 'glazed' (1.50 x 2.50 m, swings both ways)
front_door = p.swap_door('gen_doorext04', 'glazed', limits=(-90, 90))
back_door = p.door('steel', (-3.98, DOOR_B_C - 0.475, F), 90, limits=(-90, 90))

# ---------------------------------------------------------------------------------------------------- exterior sign flat above front door
es = sets.Set(p, 'exterior sign', (0, 0, F), 270, 1)
em = es.mesh
em.box((3.90, DOOR_F_C - 1.05, 2.48), (3.96, DOOR_F_C + 1.05, 2.86), PAINT, PINE_DARK)
em.face([(3.965, DOOR_F_C - 1.00, 2.52), (3.965, DOOR_F_C + 1.00, 2.52), (3.965, DOOR_F_C + 1.00, 2.82), (3.965, DOOR_F_C - 1.00, 2.82)],
        (1, 0, 0), EXT_SIGN_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
em.make()
p.room[-1].outside = True

# ---------------------------------------------------------------------------------------------------- helper for game props
def prop(number, x, y, facing, z=F, collide=True):
    s = sets.Set(p, 'prop %d %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


# ---------------------------------------------------------------------------------------------------- big hand-painted mural (FLAT on west wall!)
mural = sets.Set(p, 'mural', (0, 0, F), 270, 10)
mm = mural.mesh
mm.face([(X0 + 0.015, -7.90, 0.44), (X0 + 0.015, -2.74, 0.44), (X0 + 0.015, -2.74, 2.94), (X0 + 0.015, -7.90, 2.94)],
        (1, 0, 0), MURAL_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
mm.make()

# ---------------------------------------------------------------------------------------------------- small stage + drum kit + speakers + amp
STAGE_X0, STAGE_X1 = X0, 0.65
STAGE_Y0, STAGE_Y1 = Y0, -5.65
STAGE_Z = 0.34
st = sets.Set(p, 'stage', (0, 0, F), 270, 20)
sm = st.mesh
sm.box((STAGE_X0, STAGE_Y0, 0.0), (STAGE_X1, STAGE_Y1, STAGE_Z), STAGE_T, (220, 206, 186), solid=True)
sm.box((STAGE_X0, STAGE_Y1 - 0.02, 0.0), (STAGE_X1 + 0.02, STAGE_Y1 + 0.02, STAGE_Z + 0.01), PAINT, (42, 40, 36))
sm.box((STAGE_X1 - 0.02, STAGE_Y0, 0.0), (STAGE_X1 + 0.02, STAGE_Y1 + 0.02, STAGE_Z + 0.01), PAINT, (42, 40, 36))
# Access step on east front edge of stage
sm.box((-0.75, STAGE_Y1, 0.0), (STAGE_X1, STAGE_Y1 + 0.34, STAGE_Z * 0.5), STAGE_T, (206, 192, 174), solid=True)

# 5-piece burgundy drum kit facing +y into the hall
DKX, DKY, DKZ = -1.45, -6.92, STAGE_Z
WINE = (128, 34, 38)
CHROME = (206, 210, 214)
HEAD_C = (232, 224, 202)
BRASS = (214, 182, 92)
sm.rod((DKX, DKY - 0.22, DKZ + 0.30), (DKX, DKY + 0.22, DKZ + 0.30), 0.28, PAINT, WINE, sides=14)
# Front painted drumhead facing +y — UV x flipped so "WILLOWFIELD SOUL" reads left-to-right from the hall!
sm.face([(DKX + 0.275 * math.cos(a), DKY + 0.226, DKZ + 0.30 + 0.275 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)],
        (0, 1, 0), DRUMHEAD_T, uv=[(0.5 - 0.48 * math.cos(a), 0.5 - 0.48 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)])
for sgn in (-1, 1):
    sm.rod((DKX + sgn * 0.24, DKY + 0.14, DKZ + 0.16), (DKX + sgn * 0.34, DKY + 0.20, DKZ), 0.010, STEEL, CHROME, sides=5)
for tx, r in ((DKX - 0.16, 0.13), (DKX + 0.16, 0.15)):
    sm.rod((tx, DKY + 0.02, DKZ + 0.56), (tx, DKY - 0.02, DKZ + 0.78), r, PAINT, WINE, sides=12)
    sm.rod((tx, DKY - 0.02, DKZ + 0.78), (tx, DKY - 0.022, DKZ + 0.80), r + 0.008, STEEL, CHROME, sides=12)
sm.rod((DKX + 0.44, DKY - 0.28, DKZ + 0.16), (DKX + 0.44, DKY - 0.28, DKZ + 0.52), 0.19, PAINT, WINE, sides=12)
sm.rod((DKX + 0.44, DKY - 0.28, DKZ + 0.52), (DKX + 0.44, DKY - 0.28, DKZ + 0.54), 0.196, PAINT, HEAD_C, sides=12)
for ang in (0, 2.1, 4.2):
    sm.rod((DKX + 0.44 + 0.18 * math.cos(ang), DKY - 0.28 + 0.18 * math.sin(ang), DKZ),
           (DKX + 0.44 + 0.18 * math.cos(ang), DKY - 0.28 + 0.18 * math.sin(ang), DKZ + 0.30), 0.009, STEEL, CHROME, sides=4)
sm.rod((DKX - 0.38, DKY - 0.28, DKZ + 0.48), (DKX - 0.38, DKY - 0.28, DKZ + 0.62), 0.17, STEEL, CHROME, sides=12)
sm.rod((DKX - 0.38, DKY - 0.28, DKZ + 0.62), (DKX - 0.38, DKY - 0.28, DKZ + 0.635), 0.172, PAINT, HEAD_C, sides=12)
sm.rod((DKX - 0.38, DKY - 0.28, DKZ + 0.10), (DKX - 0.38, DKY - 0.28, DKZ + 0.48), 0.012, STEEL, CHROME, sides=5)
for ang in (0, 2.1, 4.2):
    sm.rod((DKX - 0.38, DKY - 0.28, DKZ + 0.18),
           (DKX - 0.38 + 0.20 * math.cos(ang), DKY - 0.28 + 0.20 * math.sin(ang), DKZ), 0.009, STEEL, CHROME, sides=4)
for cx, cy, h, r in (
    (DKX - 0.62, DKY - 0.08, 0.88, 0.17),
    (DKX - 0.50, DKY + 0.24, 1.24, 0.22),
    (DKX + 0.56, DKY + 0.14, 1.12, 0.26),
):
    sm.rod((cx, cy, DKZ + 0.08), (cx, cy, DKZ + h), 0.011, STEEL, CHROME, sides=5)
    for ang in (0, 2.1, 4.2):
        sm.rod((cx, cy, DKZ + 0.20), (cx + 0.22 * math.cos(ang), cy + 0.22 * math.sin(ang), DKZ), 0.009, STEEL, CHROME, sides=4)
    sm.rod((cx, cy, DKZ + h - 0.012), (cx, cy, DKZ + h + 0.008), r, STEEL, BRASS, sides=12, end_radius=r * 0.85)
# Drummer's stool
sm.rod((DKX, DKY - 0.58, DKZ + 0.08), (DKX, DKY - 0.58, DKZ + 0.50), 0.016, STEEL, CHROME, sides=6)
for ang in (0, 2.1, 4.2):
    sm.rod((DKX, DKY - 0.58, DKZ + 0.18), (DKX + 0.22 * math.cos(ang), DKY - 0.58 + 0.22 * math.sin(ang), DKZ), 0.012, STEEL, CHROME, sides=5)
sm.rod((DKX, DKY - 0.58, DKZ + 0.50), (DKX, DKY - 0.58, DKZ + 0.56), 0.16, PAINT, (36, 36, 38), sides=12)
sm.solid((DKX - 0.72, DKY - 0.72, DKZ), (DKX + 0.72, DKY + 0.36, DKZ + 1.25))

# Straight vocal microphone stand + monitor wedge
MX, MY = -0.15, -6.18
sm.rod((MX, MY, DKZ), (MX, MY, DKZ + 0.03), 0.14, STEEL, (42, 42, 44), sides=10)
sm.rod((MX, MY, DKZ + 0.03), (MX, MY, DKZ + 1.48), 0.011, STEEL, CHROME, sides=6)
sm.rod((MX, MY - 0.05, DKZ + 1.50), (MX, MY + 0.08, DKZ + 1.54), 0.022, STEEL, (54, 54, 58), sides=8)
sm.box((-0.42, -5.98, DKZ), (-0.02, -5.72, DKZ + 0.24), PAINT, (32, 32, 36))

# Guitar amp combo beside stage left
sm.box((-2.92, -7.42, DKZ), (-2.30, -7.06, DKZ + 0.54), PAINT, (32, 32, 36), solid=True)
sm.box((-2.88, -7.06, DKZ + 0.04), (-2.34, -7.04, DKZ + 0.42), PAINT, (54, 52, 50))
sm.box((-2.88, -7.06, DKZ + 0.44), (-2.34, -7.04, DKZ + 0.50), STEEL, (192, 194, 190))

# Scuffed matte-black speaker risers with slim metal corner trim (game speakers 1840 sit on top!)
for sx in (-3.45, 0.25):
    sm.box((sx - 0.22, -6.28, DKZ), (sx + 0.22, -5.84, DKZ + 0.65), PAINT, (30, 32, 36), solid=True)
    sm.box((sx - 0.23, -6.29, DKZ + 0.61), (sx + 0.23, -5.83, DKZ + 0.65), STEEL, (108, 112, 116))

# Stage open-mic poster on south wall next to stage (UV x flipped so it reads left-to-right facing +y!)
sm.face([(1.00, Y0 + 0.02, 1.38), (1.68, Y0 + 0.02, 1.38), (1.68, Y0 + 0.02, 2.06), (1.00, Y0 + 0.02, 2.06)],
        (0, 1, 0), POSTER_T, uv=[(1, 1), (0, 1), (0, 0), (1, 0)])

st.occupies((STAGE_X0, STAGE_Y0, 0.0), (STAGE_X1, STAGE_Y1 + 0.34, 1.6))
sm.make()

# Two PA speakers on risers (game model 1840 speaker_2)
prop(1840, -3.45, -6.06, 90, z=F + STAGE_Z + 0.65, collide=False)
prop(1840, 0.25, -6.06, 90, z=F + STAGE_Z + 0.65, collide=False)

# ---------------------------------------------------------------------------------------------------- tea kitchen with open serving hatch
KX0, KX1 = -1.60, 2.15
KY0, KY1 = 1.70, Y1
HX0, HX1 = -0.95, 1.35
HZ0, HZ1 = 0.95, 2.05
kt = sets.Set(p, 'tea kitchen', (0, 0, F), 270, 30)
km = kt.mesh

km.box((KX0, KY0, 0.0), (KX1, KY0 + 0.14, HZ0), BLOCK_T, (226, 218, 200), solid=True)
km.box((KX0, KY0, HZ0), (HX0, KY0 + 0.14, H - F), BLOCK_T, (226, 218, 200), solid=True)
km.box((HX1, KY0, HZ0), (KX1, KY0 + 0.14, H - F), BLOCK_T, (226, 218, 200), solid=True)
km.box((HX0, KY0, HZ1), (HX1, KY0 + 0.14, H - F), BLOCK_T, (226, 218, 200), solid=True)
km.box((KX0, KY0 - 0.015, 0.0), (KX1, KY0, 0.94), PAINT, PINE)
km.box((KX0, KY0 - 0.02, 0.0), (KX1, KY0, 0.11), PAINT, PINE_DARK)
# Serving hatch warm oak shelf ledge & timber surround
km.box((HX0 - 0.05, KY0 - 0.24, HZ0 - 0.02), (HX1 + 0.05, KY0 + 0.22, HZ0 + 0.03), PAINT, (176, 138, 92), solid=True)
km.box((HX0 - 0.05, KY0 - 0.02, HZ0), (HX0, KY0 + 0.16, HZ1), PAINT, WOOD_DARK)
km.box((HX1, KY0 - 0.02, HZ0), (HX1 + 0.05, KY0 + 0.16, HZ1), PAINT, WOOD_DARK)
km.box((HX0 - 0.05, KY0 - 0.02, HZ1), (HX1 + 0.05, KY0 + 0.16, HZ1 + 0.05), PAINT, WOOD_DARK)
km.box((HX0, KY0 - 0.42, HZ1 + 0.02), (HX1, KY0 - 0.02, HZ1 + 0.06), PAINT, (124, 92, 62))
for bx in (HX0 + 0.12, HX1 - 0.12):
    km.rod((bx, KY0 - 0.02, HZ1 - 0.24), (bx, KY0 - 0.36, HZ1 + 0.02), 0.010, STEEL, BRASS, sides=4)

# West kitchen wall with open doorway shifted SOUTH (y = 1.94 .. 2.84) so it clears the worktop completely!
km.box((KX0, KY0 + 0.14, 0.0), (KX0 + 0.14, 1.94, H - F), BLOCK_T, (226, 218, 200), solid=True)
km.box((KX0, 2.84, 0.0), (KX0 + 0.14, KY1, H - F), BLOCK_T, (226, 218, 200), solid=True)
km.box((KX0, 1.94, 2.10), (KX0 + 0.14, 2.84, H - F), BLOCK_T, (226, 218, 200), solid=True)
km.box((KX1 - 0.14, KY0 + 0.14, 0.0), (KX1, KY1, H - F), BLOCK_T, (226, 218, 200), solid=True)

# Interior cream ceramic tiled splashback
km.face([(KX0 + 0.15, KY1 - 0.012, 0.88), (KX1 - 0.15, KY1 - 0.012, 0.88), (KX1 - 0.15, KY1 - 0.012, 1.98), (KX0 + 0.15, KY1 - 0.012, 1.98)],
        (0, -1, 0), KITCH_T, tile=0.75)

# Interior kitchen worktop, sink, kettle, caddies, shelf & vintage cream fridge
km.box((KX0 + 0.16, 2.94, 0.0), (1.30, KY1 - 0.02, 0.86), PAINT, (214, 206, 186), solid=True)
km.box((KX0 + 0.15, 2.92, 0.86), (1.32, KY1 - 0.02, 0.90), STEEL, (190, 194, 198), solid=True)
km.box((0.08, 3.06, 0.90), (0.68, 3.44, 0.915), STEEL, (92, 98, 106))
km.rod((0.38, 3.25, 0.915), (0.38, 3.25, 0.922), 0.036, STEEL, (40, 42, 46), sides=8)
km.rod((-0.55, 3.24, 0.90), (-0.55, 3.24, 1.12), 0.09, STEEL, (206, 208, 202), sides=10, end_radius=0.075)
km.rod((-0.55, 3.24, 1.12), (-0.55, 3.24, 1.15), 0.024, PAINT, DARK, sides=6)
for cx, col in ((-0.92, (162, 68, 48)), (-1.12, (62, 98, 72)), (-1.30, (214, 168, 72))):
    km.rod((cx, 3.26, 0.90), (cx, 3.26, 1.07), 0.06, PAINT, col, sides=8)
km.box((-1.32, 3.30, 1.56), (1.16, KY1 - 0.02, 1.60), PAINT, WOOD_WARM)
for px in (-1.05, -0.78, -0.45, -0.10, 0.35, 0.72):
    km.rod((px, 3.42, 1.60), (px, 3.42, 1.76), 0.055, PAINT, CREAM if int(px * 10) % 2 else (112, 146, 134), sides=8)
km.box((1.38, 2.94, 0.0), (2.00, 3.55, 1.52), PAINT, (226, 222, 204), solid=True)
km.box((1.40, 2.91, 1.02), (1.98, 2.94, 1.04), PAINT, (170, 166, 154))
km.box((1.44, 2.88, 0.62), (1.47, 2.92, 0.88), STEEL, CHROME)
km.box((1.44, 2.88, 1.14), (1.47, 2.92, 1.32), STEEL, CHROME)

# Hatch ledge props: tin cash box (no till 2369!), bell, tray of mugs
km.box((-0.72, KY0 - 0.14, HZ0 + 0.03), (-0.42, KY0 + 0.08, HZ0 + 0.14), STEEL, (68, 92, 74))
km.box((-0.62, KY0 - 0.06, HZ0 + 0.14), (-0.52, KY0 + 0.00, HZ0 + 0.17), STEEL, CHROME)
km.rod((0.92, KY0 - 0.04, HZ0 + 0.03), (0.92, KY0 - 0.04, HZ0 + 0.08), 0.048, STEEL, BRASS, sides=10)
km.box((0.05, KY0 - 0.15, HZ0 + 0.03), (0.58, KY0 + 0.12, HZ0 + 0.05), PAINT, (124, 92, 62))

# Signs & clock facing south (-y)
km.face([(-0.88, KY0 - 0.018, 2.28), (1.28, KY0 - 0.018, 2.28), (1.28, KY0 - 0.018, 2.82), (-0.88, KY0 - 0.018, 2.82)],
        (0, -1, 0), HATCH_SIGN_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
km.face([(1.44, KY0 - 0.018, 1.18), (2.06, KY0 - 0.018, 1.18), (2.06, KY0 - 0.018, 1.80), (1.44, KY0 - 0.018, 1.80)],
        (0, -1, 0), MENU_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
km.face([(-1.52, KY0 - 0.018, 2.16), (-1.04, KY0 - 0.018, 2.16), (-1.04, KY0 - 0.018, 2.64), (-1.52, KY0 - 0.018, 2.64)],
        (0, -1, 0), CLOCK_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])

kt.occupies((KX0, KY0, 0.0), (KX1, KY1, H - F))
km.make()
sets.tap(p, (0.38, 3.48, F + 0.90), 270, seed=31)
sets.cup(p, (0.18, KY0 - 0.02, F + HZ0 + 0.05), 270, (238, 232, 218), mug=True, seed=32)
sets.cup(p, (0.32, KY0 - 0.04, F + HZ0 + 0.05), 250, (78, 118, 92), mug=True, seed=33)
sets.cup(p, (0.46, KY0 + 0.02, F + HZ0 + 0.05), 285, (186, 86, 62), mug=True, seed=34)

# Bin tucked neatly against south-west corner of tea kitchen under the clock
prop(1235, -1.22, 1.38, 0, z=F)

# ---------------------------------------------------------------------------------------------------- table-tennis table
TTX, TTY = -1.68, -2.55
tt = sets.Set(p, 'table tennis', (TTX, TTY, F), 270, 40)
tm = tt.mesh
tm.box((-0.76, -1.37, 0.72), (0.76, 1.37, 0.76), PAINT, (34, 82, 98), skip='Z')
tm.face([(-0.76, -1.37, 0.762), (0.76, -1.37, 0.762), (0.76, 1.37, 0.762), (-0.76, 1.37, 0.762)],
        (0, 0, 1), PING_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
for lx in (-0.58, 0.58):
    for ly in (-0.98, 0.98):
        tm.rod((lx, ly, 0.0), (lx, ly, 0.72), 0.020, STEEL, (56, 60, 64), sides=6)
    tm.rod((lx, -0.98, 0.28), (lx, 0.98, 0.28), 0.016, STEEL, (56, 60, 64), sides=5)
for sx in (-0.82, 0.82):
    tm.box((sx - 0.02, -0.02, 0.72), (sx + 0.02, 0.02, 0.92), STEEL, (42, 44, 48))
tm.box((-0.80, -0.008, 0.765), (0.80, 0.008, 0.90), PAINT, (218, 222, 214))
tm.box((-0.80, -0.012, 0.895), (0.80, 0.012, 0.915), PAINT, (242, 242, 236))
for bx, by, col in ((-0.36, -0.78, (158, 42, 38)), (0.28, 0.72, (36, 36, 38))):
    tm.rod((bx, by, 0.762), (bx, by, 0.775), 0.075, PAINT, col, sides=10)
    tm.rod((bx, by - 0.06, 0.768), (bx, by - 0.16, 0.768), 0.014, PAINT, WOOD_WARM, sides=5)
tm.rod((0.18, -0.52, 0.762), (0.18, -0.52, 0.802), 0.022, PAINT, (238, 178, 62), sides=8)
tm.solid((-0.76, -1.37, 0.0), (0.76, 1.37, 0.76))
tt.occupies((-0.84, -1.40, 0.0), (0.84, 1.40, 0.95))
tm.make()

# ---------------------------------------------------------------------------------------------------- pool table (separate game object!)
# Placed at (+1.42, -0.55), east-west (2.25 x 1.35 m): leaves 1.20 m clear aisle to corkboard AND 1.22 m clear aisle to ping-pong!
POOL_X, POOL_Y = 1.42, -0.55
prop(2964, POOL_X, POOL_Y, 270, z=F, collide=True)
prop(2965, POOL_X + 0.42, POOL_Y, 270, z=F + 0.80, collide=False)
# Vertical pool cue leaning against the east wall south of the corkboard
prop(3122, 3.60, -0.22, 270, z=F + 1.16, collide=False)

# ---------------------------------------------------------------------------------------------------- trophy cabinet (facing +x into the hall!)
tc = sets.Set(p, 'trophy cabinet', (0, 0, F), 270, 50)
tcm = tc.mesh
TCX, TCY = X0, 1.18
tcm.box((TCX, TCY - 0.64, 0.0), (TCX + 0.36, TCY + 0.64, 0.62), PAINT, WOOD_DARK)
tcm.box((TCX, TCY - 0.64, 0.62), (TCX + 0.04, TCY + 0.64, 1.98), PAINT, WOOD_DARK)
for sy in (-0.64, 0.60):
    tcm.box((TCX, TCY + sy, 0.62), (TCX + 0.34, TCY + sy + 0.04, 1.98), PAINT, WOOD_DARK)
tcm.box((TCX, TCY - 0.64, 1.94), (TCX + 0.36, TCY + 0.64, 1.98), PAINT, WOOD_DARK)
for sz in (1.06, 1.50):
    tcm.box((TCX + 0.04, TCY - 0.60, sz), (TCX + 0.32, TCY + 0.60, sz + 0.025), PAINT, WOOD_WARM)
for ty, tz, th, col in (
    (-0.38, 0.62, 0.28, BRASS), (0.0, 0.62, 0.34, (226, 198, 96)), (0.38, 0.62, 0.24, (196, 200, 206)),
    (-0.36, 1.085, 0.30, (226, 198, 96)), (0.02, 1.085, 0.26, BRASS), (0.38, 1.085, 0.22, (196, 200, 206)),
    (-0.22, 1.525, 0.28, (226, 198, 96)), (0.24, 1.525, 0.26, BRASS),
):
    tcm.box((TCX + 0.12, TCY + ty - 0.055, tz), (TCX + 0.24, TCY + ty + 0.055, tz + 0.06), PAINT, (42, 34, 28))
    tcm.rod((TCX + 0.18, TCY + ty, tz + 0.06), (TCX + 0.18, TCY + ty, tz + 0.06 + th * 0.4), 0.018, STEEL, col, sides=6)
    tcm.rod((TCX + 0.18, TCY + ty, tz + 0.06 + th * 0.4), (TCX + 0.18, TCY + ty, tz + th), 0.052, STEEL, col, sides=10, end_radius=0.072)
tcm.solid((TCX, TCY - 0.64, 0.0), (TCX + 0.36, TCY + 0.64, 1.98))
tc.occupies((TCX, TCY - 0.64, 0.0), (TCX + 0.38, TCY + 0.64, 2.02))
tcm.make()

# ---------------------------------------------------------------------------------------------------- cork noticeboard (east wall north of front door)
cb = sets.Set(p, 'corkboard', (0, 0, F), 270, 60)
cbm = cb.mesh
cbm.box((X1 - 0.04, -1.90, 1.06), (X1, -0.26, 2.08), PAINT, WOOD_DARK)
cbm.face([(X1 - 0.045, -0.31, 1.11), (X1 - 0.045, -1.85, 1.11), (X1 - 0.045, -1.85, 2.03), (X1 - 0.045, -0.31, 2.03)],
         (-1, 0, 0), CORK_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
cbm.make()

# ---------------------------------------------------------------------------------------------------- stacked folding chairs (facing south into room!)
def chair_stack(x, y, count=5, yaw_deg=270, seed=70):
    s = sets.Set(p, 'chair stack %d' % seed, (x, y, F), yaw_deg, seed)
    m_ = s.mesh
    sr = np.random.RandomState(seed)
    for i in range(count):
        z = i * 0.135
        ox = float(sr.uniform(-0.02, 0.02))
        oy = float(sr.uniform(-0.02, 0.02))
        m_.box((ox - 0.21, oy - 0.20, z + 0.42), (ox + 0.21, oy + 0.20, z + 0.46), PAINT, (94, 72, 54))
        m_.box((ox - 0.20, oy + 0.16, z + 0.58), (ox + 0.20, oy + 0.21, z + 0.84), PAINT, (94, 72, 54))
        for lx in (-0.19, 0.19):
            m_.rod((ox + lx, oy - 0.18, z), (ox + lx, oy + 0.18, z + 0.43), 0.014, STEEL, (124, 128, 132), sides=5)
            m_.rod((ox + lx, oy + 0.18, z), (ox + lx, oy + 0.18, z + 0.84), 0.014, STEEL, (124, 128, 132), sides=5)
    top_z = (count - 1) * 0.135 + 0.86
    m_.solid((-0.24, -0.22, 0.0), (0.24, 0.24, top_z))
    s.occupies((-0.26, -0.24, 0.0), (0.26, 0.26, top_z))
    m_.make()


chair_stack(2.74, 3.22, count=5, yaw_deg=270, seed=71)
chair_stack(3.32, 3.22, count=4, yaw_deg=262, seed=72)

# ---------------------------------------------------------------------------------------------------- neighbours' tea corner table + folding chairs
TX, TY = 2.35, -6.45
tbl = sets.Set(p, 'tea table', (TX, TY, F), 270, 80)
tbm = tbl.mesh
tbm.box((-0.46, -0.46, 0.70), (0.46, 0.46, 0.745), PAINT, (198, 186, 158), solid=True)
for lx in (-0.40, 0.40):
    for ly in (-0.40, 0.40):
        tbm.rod((lx, ly, 0.0), (lx, ly, 0.70), 0.018, STEEL, (82, 86, 90), sides=6)
tbm.rod((0.12, 0.08, 0.745), (0.12, 0.08, 0.825), 0.095, PAINT, (58, 92, 118), sides=10)
tbm.solid((-0.46, -0.46, 0.0), (0.46, 0.46, 0.745))
tbl.occupies((-0.48, -0.48, 0.0), (0.48, 0.48, 0.85))
tbm.make()
sets.cup(p, (TX - 0.20, TY + 0.16, F + 0.745), 140, (238, 232, 218), mug=True, seed=81)
sets.cup(p, (TX - 0.14, TY - 0.22, F + 0.745), 35, (168, 76, 56), mug=True, seed=82)
# Folding chairs (1810 front is -y in model coords; in Set(facing=270), local == building!):
#   270 -> faces -y (south), 90 -> faces +y (north), 0 -> faces +x (east), 180 -> faces -x (west)
prop(1810, TX, TY + 0.76, 270)    # north side facing south (-y) into table
prop(1810, TX, TY - 0.76, 90)     # south side facing north (+y) into table
prop(1810, TX + 0.76, TY, 180)    # east side facing west (-x) into table

# Spectator folding chairs along west wall below mural facing east (+x) toward table-tennis
prop(1810, -3.50, -3.95, 0)
prop(1810, -3.50, -4.75, 0)

# Warm potted plant near north-east bay corner
prop(2253, 3.22, 2.28, 0, z=F + 0.27)

# Ribbed entrance doormats inside both doors
mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 90)
mats.mesh.face([(2.78, DOOR_F_RAW[0] + 0.12, F + 0.005), (3.68, DOOR_F_RAW[0] + 0.12, F + 0.005),
                (3.68, DOOR_F_RAW[1] - 0.12, F + 0.005), (2.78, DOOR_F_RAW[1] - 0.12, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(-3.82, DOOR_B_C - 0.44, F + 0.005), (-3.02, DOOR_B_C - 0.44, F + 0.005),
                (-3.02, DOOR_B_C + 0.44, F + 0.005), (-3.82, DOOR_B_C + 0.44, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# ---------------------------------------------------------------------------------------------------- caged twin fluorescent tubes
lt = sets.Set(p, 'caged tubes', (0, 0, F), 270, 95)
lm = lt.mesh
CEIL_H = H - F
for lx, ly in ((-2.0, -4.4), (1.8, -4.4), (-2.0, -0.4), (1.8, -0.4), (0.2, 2.65)):
    top = CEIL_H - 0.02
    base = top - 0.14
    for ox in (-0.48, 0.48):
        lm.rod((lx + ox, ly, base + 0.04), (lx + ox, ly, top), 0.008, STEEL, (64, 66, 70), sides=4)
    lm.box((lx - 0.62, ly - 0.09, base + 0.03), (lx + 0.62, ly + 0.09, base + 0.075), STEEL, (192, 198, 192))
    for oy in (-0.038, 0.038):
        lm.rod((lx - 0.58, ly + oy, base), (lx + 0.58, ly + oy, base), 0.017, sets.WHITE, (250, 254, 244), sides=6)
    for ox in (-0.60, -0.20, 0.20, 0.60):
        lm.rod((lx + ox, ly - 0.095, base + 0.03), (lx + ox, ly - 0.095, base - 0.04), 0.005, STEEL, (54, 56, 60), sides=3)
        lm.rod((lx + ox, ly - 0.095, base - 0.04), (lx + ox, ly + 0.095, base - 0.04), 0.005, STEEL, (54, 56, 60), sides=3)
        lm.rod((lx + ox, ly + 0.095, base - 0.04), (lx + ox, ly + 0.095, base + 0.03), 0.005, STEEL, (54, 56, 60), sides=3)
    for oy in (-0.095, 0.095):
        lm.rod((lx - 0.60, ly + oy, base - 0.04), (lx + 0.60, ly + oy, base - 0.04), 0.005, STEEL, (54, 56, 60), sides=3)
lm.make()

# ---------------------------------------------------------------------------------------------------- people (life.Home: neighbours of every age)
# Clear straight paths along x = -0.20 (wide aisle between table-tennis and pool table!) and east aisle at x = 3.15
h = life.Home(p)
h.away_during('FINALEC')
h.point('street', 5.20, DOOR_F_C, -3.46)
h.point('entry', 2.40, DOOR_F_C, F)
h.point('entry_n', 3.15, DOOR_F_C, F)
h.point('cork_pt', 3.15, -1.10, F)
h.point('center', -0.20, -2.75, F)
h.point('aisle_n', -0.20, 0.70, F)
h.point('hatch_front', 0.20, 1.00, F)
h.point('west_hall', -2.75, 0.70, F)
h.point('kitchen_out', -2.75, 2.38, F)
h.point('kitchen_door', -1.55, 2.38, F)
h.point('kitchen_in', 0.15, 2.38, F)
h.point('stage_east', 0.95, -4.55, F)
h.point('tea_west', 1.45, -6.45, F)
h.point('tt_south', -1.68, -4.55, F)

h.link('street', 'entry', 'center', 'aisle_n', 'hatch_front')
h.link('entry', 'entry_n', 'cork_pt')
h.link('aisle_n', 'west_hall', 'kitchen_out', 'kitchen_door', 'kitchen_in')
h.link('center', 'stage_east', 'tea_west')
h.link('stage_east', 'tt_south')

# Distinct spots matching the chair & furniture orientations (sit spot faces open floor!)
h.spot('tea_lady_hatch', 'kitchen_in', (0.15, 2.35), (0, -1), 'stand', F)
h.spot('tea_lady_sink', 'kitchen_in', (0.38, 2.55), (0, 1), 'wash', F)
h.spot('hall_seat', 'tt_south', (-3.42, -4.75), (1, 0), 'sit', F, up=0.09)
h.spot('tea_visit', 'tea_west', (1.45, -6.45), (1, 0), 'look', F)
h.spot('coach_pool', 'aisle_n', (0.05, -0.55), (1, 0), 'stand', F)
h.spot('watch_board', 'cork_pt', (3.15, -1.10), (1, 0), 'look', F)
h.spot('tt_watch', 'tt_south', (-1.68, -4.35), (0, 1), 'stand', F)
h.spot('stage_watch', 'stage_east', (0.75, -5.10), (-1, -1), 'look', F)

# Away point around south-east corner out of sight from all windows & doors
h.away(8.5, -18.5, -3.46)

# Staggered schedules: at most 1 person per animation type and 1 per spot at any hour!
h.person(10, 'woman', {7: 'out', 9: 'tea_lady_hatch', 12: 'tea_lady_sink', 14: 'hall_seat', 16: 'out'})     # older tea lady (BFOST)
h.person(14, 'man', {7: 'out', 10: 'coach_pool', 13: 'stage_watch', 16: 'tea_visit', 20: 'out'})          # older estate uncle (BMORI)
h.person(69, 'woman', {7: 'out', 11: 'watch_board', 18: 'out'})                                            # young neighbour (SBFYST)
h.person(170, 'man', {7: 'out', 11: 'tea_visit', 13: 'tt_watch', 17: 'coach_pool', 20: 'out'})            # young drummer/player (SOMYST)

# ---------------------------------------------------------------------------------------------------- indoor zone, openings & goals
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.YouthClubLS]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

p.street = local(5.5, DOOR_F_C, -3.1)
p.opening((X1, DOOR_F_Y[0], F), (3.92, DOOR_F_Y[1], DOOR_F_TOP), axis=0)
p.opening((-4.06, DOOR_B[0], F), (X0, DOOR_B[1], DOOR_B[2]), axis=0)
p.opening((X1, E_SOUTH_SPAN[0], SILL), (4.805, E_SOUTH_SPAN[1], HEAD), axis=0)
p.opening((X1, E_NORTH_SPAN[0], SILL), (4.805, E_NORTH_SPAN[1], HEAD), axis=0)
p.opening((-5.008, W_BAY_SPAN[0], SILL), (X0, W_BAY_SPAN[1], HEAD), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (2.40, DOOR_F_C),
    'back door inside': (-2.65, DOOR_B_C),
    'tea hatch': (0.20, 1.00),
    'tea kitchen inside': (0.05, 2.38),
    'table tennis': (-0.25, -2.55),
    'pool table': (0.05, -0.55),
    'stage front': (0.05, -4.75),
    'mural view': (-1.10, -4.85),
    'trophy cabinet': (-2.80, 1.18),
    'corkboard': (3.15, -1.10),
    'tea table': (1.45, -6.45),
}.items()}

EYES = [local(*q) for q in (
    (2.55, DOOR_F_C, F + 1.65),
    (-2.65, DOOR_B_C, F + 1.65),
    (-0.20, -2.75, F + 1.65),
    (-0.20, 0.70, F + 1.65),
    (0.05, 2.38, F + 1.65),
    (-1.80, -4.60, F + 1.65),
    (1.30, -5.20, F + 1.65),
    (2.85, -0.35, F + 1.65),
    (-2.90, -0.60, F + 1.65),
    (2.85, 2.35, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=74, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((16.5, -2.75, -1.5), (3.8, -2.75, -1.7), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-0.1, -2.25, 17.5), (-0.1, -2.22, F), (1280, 800), 52, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((3.10, -2.65, F + 1.72), (-2.10, -4.55, F + 1.20), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-0.25, -5.25, F + 1.72), (0.20, 2.25, F + 1.35), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    back = look((-14.0, 1.5, -1.5), (-4.0, 1.2, -1.7), (1280, 800), 62)
    back.save(os.path.join(folder, 'back.png'))
    prog = Image.new('RGB', (1600, 900))
    for i, img in enumerate((front, above, inside_1, inside_2)):
        prog.paste(img.resize((800, 450), Image.Resampling.LANCZOS), (800 * (i % 2), 450 * (i // 2)))
    prog.save(os.path.join(folder, 'progress.png'))


if __name__ == '__main__':
    if '--quick' not in sys.argv:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
    folder = p.save()
    print(folder)
    pictures_out()
