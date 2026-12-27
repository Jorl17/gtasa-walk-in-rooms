"""Starlight Show Orchestra Rehearsal Room in Las Venturas (vegasnfrates05 at 1029, 2083).

Two welded 40-ft shipping containers on the east yard side (the blue 1-high container at y=-2.49..2.51 and the red 2-high
container at y=2.51..7.51) form a 9.54 x 9.58 x 3.80 m converted rehearsal room for a 1992 Las Venturas casino show orchestra.

Inside:
- Aged oak plank floor with yellow/white/red gaffer-tape stage arcs, X marks, drum-riser edge tape, and taped XLR cables
- Full-height dark matte painted container walls with framed moulded egg-box acoustic panels and thick pleated burgundy
  velvet curtains on iron rods
- Dark steel-ribbed ceiling with exposed conduit and six warm four-sided brass/iron hanging lanterns
- Raised carpeted drum riser (0.40 m) with a 5-piece vintage show drum kit (burgundy shells, chrome hoops, brass cymbals, throne)
- Half-circle of 6 padded burgundy rehearsal chairs and tripod music stands with printed sheet music, facing the conductor's
  tall stool and open orchestra score stand with baton
- Handcrafted thin-profile upright double bass on an A-frame stand with spruce top, f-holes, mahogany back, strings, and bow
- Open velvet-lined brass instrument cases (trumpet, trombone, French horn) on a walnut north bench + trumpet case on a leg stool
- Two-tier rolling brass-and-walnut tea trolley with stainless urn, ceramic teacups, sugar bowl, biscuits, and tea tin
- Music librarian's walnut desk, pigeonhole score cabinet, rotary phone, clipboard, noticeboard with one subtle 1992 note
- Stacked flight cases, vintage monitor amp, spare folding chairs, waste bin, side table with mutes, and coat rack

Doors and windows cut cleanly to match vegasnfrates05:
- East double 'portal' entrance (two 0.95 x 2.10 leaves) on the blue container facing the yard
- East 'steel' stage/gear door (0.95 x 2.10) on the red container facing the yard
- East horizontal observation window on the red container
- Two tall acoustic windows on the south corrugated blue container wall facing the yard alcove
"""
import math
import os
import random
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

p = Place('OrchestraLV', 'vegasnfrates05', (1029, 2083), 102540, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of vegasnfrates05 (aligned with world axes, pos = 1029.36, 2082.85, 13.92):
# Concrete yard floor is flat at local z = -4.100 (world 9.822).
# Container bottom edges sit at local z = -3.992, roof at +0.008.
# Room spans blue container (y=-2.49..2.51) + red container (y=2.51..7.51), x=0.01..10.01.
YARD = -4.100
F = -3.940                  # 16 cm step up from concrete yard (-4.100), 5.2 cm above container bottom (-3.992)
C = -0.140                  # 3.80 m ceiling under container roof (+0.008)
H = C - F                   # 3.80 m interior height

# Outer faces of vegasnfrates05 (measured directly from DFF):
OUT_X0, OUT_X1 = 0.0106, 10.008
OUT_Y0, OUT_Y1 = -2.492, 7.508

# Inner faces of our insulated acoustic container shell:
X0, X1 = 0.25, 9.79
Y0, Y1 = -2.28, 7.30

# Door openings (sized 2.5-3.5 cm SMALLER than the door leaves on sides & top so leaves cleanly cover the edges!):
# Main double 'portal' door on blue container east front (+x): leaves hinged at y = -0.955 and +0.955 (0.95 x 2.10 each)
DOOR_MAIN = (-0.925, 0.925, F + 2.065)
# Stage/gear 'steel' door on red container east front (+x): leaf hinged at y = 4.525 (0.95 x 2.10)
DOOR_SIDE_Y = 4.525
DOOR_SIDE = (DOOR_SIDE_Y + 0.03, DOOR_SIDE_Y + 0.92, F + 2.065)

# Observation window on red container east front (+x, south of side door)
WIN_E = (2.82, 4.18, F + 1.05, F + 2.30)
EAST_GLASS = 9.93

# Two tall acoustic windows on south corrugated blue wall (-y, facing yard alcove)
WIN_S1 = (2.60, 4.70)
WIN_S2 = (6.10, 8.20)
SILL_S, HEAD_S = F + 1.00, F + 2.55
SOUTH_GLASS = -2.42


# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def mk_tex(name, img, plain=False):
    return p.texture(name, img, plain=plain)


rng = np.random.RandomState(201)


def grain_tex(name, base_rgb, streak_dir=0, noise_amt=5.0, streak_amt=10.0, size=128):
    """Rich seamless sRGB material texture (avoids gamma washout from bright vertex colour)."""
    arr = np.full((size, size, 3), base_rgb, dtype=float)
    r = np.random.RandomState(abs(hash(name)) % 10000)
    if streak_amt > 0:
        for i in range(0, size, 4):
            d = r.uniform(-streak_amt, streak_amt)
            if streak_dir == 0:
                arr[i:i + 2, :, :] += d
            else:
                arr[:, i:i + 2, :] += d
    arr += r.normal(0, noise_amt, (size, size, 1))
    return mk_tex(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


# Dedicated rich sRGB material textures (colour=(255,255,255) preserves true deep 1992 tones!)
WHITE = (255, 255, 255)
CREAM = (238, 228, 204)
INK = (34, 28, 24)
BURG_RGB = (112, 26, 30)
BRASS_RGB = (206, 162, 62)

BURG_T = grain_tex('or_burg', (104, 24, 28), streak_amt=0, noise_amt=4.5, size=64)          # deep burgundy vinyl/velvet
GREEN_VEL_T = grain_tex('or_gvel', (24, 68, 44), streak_amt=0, noise_amt=4.0, size=64)     # deep forest green velvet
WALNUT_T = grain_tex('or_walnut', (88, 56, 34), streak_dir=0, noise_amt=4.0, streak_amt=9.0)
OAK_DARK_T = grain_tex('or_oakdk', (118, 78, 46), streak_dir=0, noise_amt=4.5, streak_amt=10.0)
MAHOG_T = grain_tex('or_mahog', (96, 40, 24), streak_dir=1, noise_amt=3.5, streak_amt=8.0)
IRON_T = grain_tex('or_iron', (38, 38, 42), streak_amt=0, noise_amt=3.5, size=64)          # matte black-iron steel
BRASS_T = grain_tex('or_brass', (208, 164, 62), streak_dir=0, noise_amt=5.0, streak_amt=7.0, size=64)
BRASS_DK_T = grain_tex('or_brasdk', (134, 98, 40), streak_amt=0, noise_amt=4.5, size=64)
CHROME_T = grain_tex('or_chrome', (188, 192, 198), streak_dir=1, noise_amt=4.5, streak_amt=8.0, size=64)
IVORY_T = grain_tex('or_ivory', (228, 218, 194), streak_amt=0, noise_amt=3.5, size=64)
TAPE_Y_T = grain_tex('or_tapey', (228, 186, 52), streak_amt=0, noise_amt=3.0, size=32)
TAPE_W_T = grain_tex('or_tapew', (224, 220, 206), streak_amt=0, noise_amt=3.0, size=32)
TAPE_R_T = grain_tex('or_taper', (184, 46, 38), streak_amt=0, noise_amt=3.0, size=32)
TAPE_B_T = grain_tex('or_tapeb', (48, 122, 186), streak_amt=0, noise_amt=3.0, size=32)
CASE_T = grain_tex('or_case', (34, 30, 28), streak_amt=0, noise_amt=5.0, size=64)
MANILA_T = grain_tex('or_manila', (208, 184, 134), streak_amt=0, noise_amt=4.0, size=64)
NAVY_BIND_T = grain_tex('or_navyb', (42, 60, 84), streak_amt=0, noise_amt=3.5, size=64)
BISCUIT_T = grain_tex('or_bisc', (186, 138, 76), streak_amt=0, noise_amt=6.0, size=32)

# 1. Warm aged oak rehearsal floor planks (seamless, NOT checked)
fl_arr = np.zeros((256, 256, 3), dtype=float)
fl_arr[:, :] = (132, 88, 52)
for row in range(8):
    y0, y1 = row * 32, (row + 1) * 32
    shade = rng.uniform(-16, 14)
    warmth = rng.uniform(-6, 8)
    fl_arr[y0:y1, :] += np.array([shade + warmth, shade * 0.85, shade * 0.6])
    for g in range(6):
        gy = y0 + rng.randint(2, 30)
        fl_arr[gy:gy + 1, :] += rng.uniform(-12, 8)
    fl_arr[y0:y0 + 2, :] *= 0.45
    jx = (row * 89 + 37) % 256
    fl_arr[y0:y1, jx:jx + 2] *= 0.50
fl_arr += rng.normal(0, 4.5, (256, 256, 1))
FLOOR_T = mk_tex('or_woodflr', Image.fromarray(np.clip(fl_arr, 0, 255).astype(np.uint8)), plain=True)

# 2. Dark matte painted container interior wall with subtle vertical rib shading
wl_arr = np.zeros((128, 128, 3), dtype=float)
wl_arr[:, :] = (82, 76, 68)
for x in range(0, 128, 16):
    wl_arr[:, x:x + 4] += 10
    wl_arr[:, x + 4:x + 8] += 4
    wl_arr[:, x + 8:x + 12] -= 10
    wl_arr[:, x + 12:x + 16] -= 4
wl_arr += rng.normal(0, 3.5, (128, 128, 1))
WALL_T = mk_tex('or_wall', Image.fromarray(np.clip(wl_arr, 0, 255).astype(np.uint8)), plain=True)

# 3. Dark acoustic ceiling painted metal ribs (NOT gun_ceiling1128!)
cl_arr = np.zeros((128, 128, 3), dtype=float)
cl_arr[:, :] = (50, 46, 42)
for y in range(0, 128, 16):
    cl_arr[y:y + 5, :] += 10
    cl_arr[y + 8:y + 13, :] -= 8
cl_arr += rng.normal(0, 3.0, (128, 128, 1))
CEIL_T = mk_tex('or_ceil', Image.fromarray(np.clip(cl_arr, 0, 255).astype(np.uint8)), plain=True)

# 4. Egg-box acoustic foam / moulded cardboard carton texture (bumped 3D dimples!)
ey, ex = np.mgrid[0:128, 0:128].astype(float)
cx = ((ex % 16) - 8.0) / 8.0
cy = ((ey % 16) - 8.0) / 8.0
rr = np.sqrt(cx ** 2 + cy ** 2)
cup = np.clip(1.0 - rr * 1.15, 0.0, 1.0)
dx_e = (cx * (rr < 0.85)) * -30.0
dy_e = (cy * (rr < 0.85)) * -30.0
base_e = 144 + cup * 34 + dx_e + dy_e + rng.normal(0, 4.5, (128, 128))
seam = ((ex < 2) | (ey < 2) | ((ex >= 63) & (ex < 65)) | ((ey >= 63) & (ey < 65)))
base_e = np.where(seam, base_e * 0.56, base_e)
egg_rgb = np.stack([base_e + 8, base_e + 2, base_e - 10], -1)
EGG_T = mk_tex('or_eggbox', Image.fromarray(np.clip(egg_rgb, 40, 230).astype(np.uint8)), plain=True)

# 5. Thick burgundy pleated velvet curtain fabric
vy, vx = np.mgrid[0:128, 0:128].astype(float)
pleat = np.sin(vx * 2.0 * math.pi / 21.333)
weave = rng.normal(0, 3.0, (128, 128))
vr = np.clip(104 + pleat * 30 + weave, 24, 168)
vg = np.clip(22 + pleat * 8 + weave * 0.5, 8, 52)
vb = np.clip(26 + pleat * 9 + weave * 0.5, 10, 56)
CURTAIN_T = mk_tex('or_curtain', Image.fromarray(np.stack([vr, vg, vb], -1).astype(np.uint8)), plain=True)

# 6. Dark low-pile drum rug / ribbed doormat
rug_arr = np.clip(np.array([40, 36, 36], float) + rng.normal(0, 6.0, (128, 128, 3)), 18, 76)
DRUM_RUG_T = mk_tex('or_drumrug', Image.fromarray(rug_arr.astype(np.uint8)), plain=True)

# 7. Yellow/black hazard edge tape for the drum riser
haz = Image.new('RGB', (128, 32), (222, 182, 36))
dh = ImageDraw.Draw(haz)
for i in range(-32, 160, 28):
    dh.polygon([(i, 32), (i + 14, 32), (i + 30, 0), (i + 16, 0)], fill=(28, 26, 24))
HAZ_T = mk_tex('or_hazard', haz, plain=True)

# 8. Printed sheet music page (for orchestra music stands)
sheet = Image.new('RGB', (256, 256), (242, 234, 212))
ds = ImageDraw.Draw(sheet)
ds.line((128, 0, 128, 256), fill=(182, 170, 146), width=3)
ds.text((64, 18), 'STARLIGHT MEDLEY', font=font(10, 'georgiab'), fill=(36, 30, 26), anchor='mm')
ds.text((192, 18), 'BRASS / TPT I', font=font(9, 'arialbd'), fill=(90, 30, 28), anchor='mm')
for page_x in (14, 142):
    for staff in range(6):
        sy = 36 + staff * 34
        for line in range(5):
            ds.line((page_x, sy + line * 3, page_x + 100, sy + line * 3), fill=(52, 46, 42), width=1)
        for bx in (page_x + 32, page_x + 66, page_x + 100):
            ds.line((bx, sy, bx, sy + 12), fill=(52, 46, 42), width=1)
        nrng = random.Random(staff * 13 + page_x)
        for nx in range(page_x + 8, page_x + 96, 9):
            ny = sy + nrng.randint(-1, 12)
            ds.ellipse((nx - 2, ny - 2, nx + 2, ny + 2), fill=(26, 22, 20))
            ds.line((nx + 2, ny, nx + 2, ny - 8), fill=(26, 22, 20), width=1)
SHEET_T = mk_tex('or_sheet', sheet)

# 9. Bass drum front calfskin head
dhead = Image.new('RGB', (256, 256), (234, 218, 184))
ddh = ImageDraw.Draw(dhead)
ddh.ellipse((8, 8, 248, 248), outline=(126, 32, 30), width=8)
ddh.ellipse((22, 22, 234, 234), outline=(176, 138, 62), width=3)
ddh.text((128, 92), 'STARLIGHT', font=font(32, 'arialbd'), fill=(92, 24, 26), anchor='mm')
ddh.text((128, 134), 'ORCHESTRA', font=font(24, 'arialbd'), fill=(36, 28, 24), anchor='mm')
ddh.text((128, 174), 'LAS VENTURAS', font=font(16, 'arialbd'), fill=(116, 82, 32), anchor='mm')
ddh.ellipse((158, 194, 198, 226), fill=(22, 18, 16))
DRUMHEAD_T = mk_tex('or_drumhead', dhead)

# 10. Crisp 1024x256 brass-and-wood exterior sign over the main double door
ext = Image.new('RGB', (1024, 256), (44, 20, 22))
de = ImageDraw.Draw(ext)
de.rectangle((12, 12, 1011, 243), outline=BRASS_RGB, width=10)
de.rectangle((28, 28, 995, 227), outline=(146, 110, 46), width=4)
de.text((512, 92), 'STARLIGHT ORCHESTRA', font=font(68, 'arialbd'), fill=CREAM, anchor='mm')
de.text((512, 178), 'REHEARSAL ROOM B  -  EST. 1984', font=font(36, 'arialbd'), fill=BRASS_RGB, anchor='mm')
EXT_SIGN_T = mk_tex('or_extsign', ext)

# 11. Stencil sign above red stage/gear door
stg = Image.new('RGB', (512, 128), (118, 44, 42))
dst = ImageDraw.Draw(stg)
dst.rectangle((6, 6, 505, 121), outline=CREAM, width=4)
dst.text((256, 46), 'STAGE & GEAR DOOR', font=font(32, 'arialbd'), fill=CREAM, anchor='mm')
dst.text((256, 90), 'KEEP CLEAR  -  LOADING ZONE', font=font(20, 'arialbd'), fill=(238, 204, 120), anchor='mm')
STAGE_SIGN_T = mk_tex('or_stgsign', stg)

# 12. 1992 rehearsal noticeboard with ONE subtle joke
board = Image.new('RGB', (512, 256), (138, 104, 66))
b_arr = np.asarray(board, float) + rng.normal(0, 8, (256, 512, 1))
board = Image.fromarray(np.clip(b_arr, 0, 255).astype(np.uint8))
db = ImageDraw.Draw(board)
db.rectangle((4, 4, 507, 251), outline=(66, 42, 24), width=8)
db.rectangle((24, 24, 228, 228), fill=(242, 236, 218), outline=(140, 130, 112), width=2)
db.ellipse((120, 30, 130, 40), fill=(182, 42, 36))
db.text((126, 56), 'CALL SHEET', font=font(20, 'arialbd'), fill=BURG_RGB, anchor='mm')
db.line((38, 72, 214, 72), fill=INK, width=2)
for i, ln in enumerate(('Tue  13:00  Horns', 'Wed  14:00  Full', 'Thu  19:00  Dress', 'Fri  20:00  Show', 'Sat  20:00  Show')):
    db.text((42, 92 + i * 24), ln, font=font(16, 'arialbd'), fill=INK, anchor='lm')
db.rectangle((256, 30, 480, 152), fill=(244, 232, 168), outline=(182, 168, 108), width=2)
db.ellipse((362, 36, 372, 46), fill=(42, 96, 148))
db.text((368, 66), 'LOST: 1 TRUMPET MUTE', font=font(15, 'arialbd'), fill=BURG_RGB, anchor='mm')
db.text((368, 92), 'and my patience.', font=font(15, 'arialbd'), fill=INK, anchor='mm')
db.text((368, 122), '- See Hal (chair 3)', font=font(14, 'arial'), fill=(64, 54, 42), anchor='mm')
db.rectangle((276, 170, 460, 230), fill=(232, 236, 238), outline=(132, 144, 150), width=2)
db.text((368, 190), 'COFFEE POT OFF AT 22:00', font=font(12, 'arialbd'), fill=INK, anchor='mm')
db.text((368, 212), 'Empty grounds in yard bin!', font=font(12, 'arial'), fill=BURG_RGB, anchor='mm')
NOTICE_T = mk_tex('or_notice', board)

# 13. Vintage 1992 Casino Showbill Poster
poster = Image.new('RGB', (256, 512), (34, 22, 34))
dp = ImageDraw.Draw(poster)
dp.rectangle((8, 8, 247, 503), outline=BRASS_RGB, width=5)
dp.rectangle((18, 18, 237, 493), outline=BURG_RGB, width=3)
dp.text((128, 62), 'LAS VENTURAS', font=font(18, 'arialbd'), fill=BRASS_RGB, anchor='mm')
dp.text((128, 118), 'STARLIGHT', font=font(36, 'arialbd'), fill=CREAM, anchor='mm')
dp.text((128, 166), 'SUMMER REVUE', font=font(20, 'arialbd'), fill=BRASS_RGB, anchor='mm')
dp.text((128, 208), '1992', font=font(32, 'arialbd'), fill=(224, 102, 72), anchor='mm')
for dx in (-76, -30, 30, 76):
    dp.polygon([(128, 385), (128 + dx - 18, 250), (128 + dx + 18, 250)], fill=(68, 52, 54))
dp.ellipse((82, 315, 174, 407), fill=(198, 154, 64), outline=CREAM, width=3)
dp.ellipse((100, 333, 156, 389), fill=(34, 22, 34))
dp.text((128, 452), 'NIGHTLY 8 & 11 PM', font=font(16, 'arialbd'), fill=CREAM, anchor='mm')
POSTER_T = mk_tex('or_poster', poster)

# 14. Plain spruce grain + upright bass spruce front with ONE pair of f-holes
sp_arr = np.full((128, 128, 3), (196, 140, 70), dtype=float) + rng.normal(0, 3.5, (128, 128, 1))
for x in range(0, 128, 4):
    sp_arr[:, x:x + 1, :] -= 7
SPRUCE_T = mk_tex('or_spruce', Image.fromarray(np.clip(sp_arr, 0, 255).astype(np.uint8)), plain=True)

bass_f = Image.new('RGB', (128, 256), (196, 140, 70))
b_noise = np.asarray(bass_f, float) + rng.normal(0, 3.5, (256, 128, 1))
for x in range(0, 128, 4):
    b_noise[:, x:x + 1, :] -= 7
bass_f = Image.fromarray(np.clip(b_noise, 0, 255).astype(np.uint8))
dbf = ImageDraw.Draw(bass_f)
for sx in (28, 100):
    dbf.arc((sx - 12, 86, sx + 12, 168), 250, 110, fill=(26, 16, 12), width=5)
    dbf.ellipse((sx - 7, 82, sx + 3, 94), fill=(26, 16, 12))
    dbf.ellipse((sx - 3, 160, sx + 7, 172), fill=(26, 16, 12))
BASS_T = mk_tex('or_bass', bass_f)

# 15. Amber frosted lantern glass
lan_g = Image.new('RGB', (64, 64), (248, 206, 118))
dl = ImageDraw.Draw(lan_g)
dl.rectangle((0, 0, 63, 63), outline=(146, 98, 42), width=3)
dl.ellipse((14, 16, 50, 48), fill=(255, 236, 176))
LANTERN_T = mk_tex('or_lantern', lan_g, plain=True)


# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=WHITE):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(C, C)]:
            z1 = min(g0, C)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, WALL_T, WHITE, 1.6)
            z = max(z, g1)
    for z0, z1, thick in ((F, F + 0.12, 0.025), (C - 0.10, C, 0.03)):
        sk = 'Z' if z1 == C else ''
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, IRON_T, WHITE, skip=sk)


def solid_wall(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(C, C)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.10 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Main wooden floor + doorway thresholds up to outer wall face (skip hidden bottom faces)
flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 1.35)
flat(X1, DOOR_MAIN[0], OUT_X1 - 0.004, DOOR_MAIN[1], F, True, FLOOR_T, 1.35)
flat(X1, DOOR_SIDE[0], OUT_X1 - 0.004, DOOR_SIDE[1], F, True, FLOOR_T, 1.35)
m.solid((X0 - 0.10, Y0 - 0.10, YARD), (OUT_X1, Y1 + 0.10, F))

# Steel entry steps strictly outside OUT_X1 (no overlap with cut.frame!)
m.box((OUT_X1 + 0.005, DOOR_MAIN[0] - 0.08, YARD), (OUT_X1 + 0.28, DOOR_MAIN[1] + 0.08, F - 0.06), IRON_T, WHITE, solid=True)
m.box((OUT_X1 + 0.005, DOOR_SIDE[0] - 0.08, YARD), (OUT_X1 + 0.28, DOOR_SIDE[1] + 0.08, F - 0.06), IRON_T, WHITE, solid=True)

# Ceiling with exposed dark structural I-beams and electrical conduit (skip='Z' hides unseen tops under roof!)
flat(X0, Y0, X1, Y1, C, False, CEIL_T, 1.5, light=1.08)
for by in (-0.10, 2.51, 5.05):
    m.box((X0, by - 0.08, C - 0.14), (X1, by + 0.08, C), IRON_T, WHITE, skip='Z')
for bx in (2.5, 5.2, 7.8):
    m.box((bx - 0.05, Y0, C - 0.09), (bx + 0.05, Y1, C), IRON_T, WHITE, skip='Z')
for cy in (0.65, 4.10):
    m.rod((X0, cy, C - 0.12), (X1, cy, C - 0.12), 0.022, CHROME_T, WHITE, sides=6)

east_holes = [
    (DOOR_MAIN[0], DOOR_MAIN[1], F, DOOR_MAIN[2]),
    (DOOR_SIDE[0], DOOR_SIDE[1], F, DOOR_SIDE[2]),
    (WIN_E[0], WIN_E[1], WIN_E[2], WIN_E[3]),
]
south_holes = [
    (WIN_S1[0], WIN_S1[1], SILL_S, HEAD_S),
    (WIN_S2[0], WIN_S2[1], SILL_S, HEAD_S),
]

wall(0, X0, Y0, Y1, 1)
wall(0, X1, Y0, Y1, -1, east_holes)
wall(1, Y0, X0, X1, 1, south_holes)
wall(1, Y1, X0, X1, -1)

solid_wall(0, X0, Y0, Y1, -1)
solid_wall(0, X1, Y0, Y1, 1, east_holes)
solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(1, Y1, X0, X1, 1)

# Slim vertical interior trim strips along door frames (0.015 m inside cut.frame — zero coplanar overlap!)
for ya, yb, zt in ((DOOR_MAIN[0], DOOR_MAIN[1], DOOR_MAIN[2]), (DOOR_SIDE[0], DOOR_SIDE[1], DOOR_SIDE[2])):
    m.box((X1 - 0.02, ya - 0.05, F), (X1 + 0.002, ya, zt + 0.05), IRON_T, WHITE)
    m.box((X1 - 0.02, yb, F), (X1 + 0.002, yb + 0.05, zt + 0.05), IRON_T, WHITE)
    m.box((X1 - 0.02, ya - 0.05, zt), (X1 + 0.002, yb + 0.05, zt + 0.05), IRON_T, WHITE)
# Threshold riser strip under both doorways flush with OUT_X1+0.005 (no side faces matching cut.frame!)
m.box((X1 + 0.005, DOOR_MAIN[0] + 0.005, YARD), (OUT_X1, DOOR_MAIN[1] - 0.005, F - 0.005), IRON_T, WHITE, solid=True)
m.box((X1 + 0.005, DOOR_SIDE[0] + 0.005, YARD), (OUT_X1, DOOR_SIDE[1] - 0.005, F - 0.005), IRON_T, WHITE, solid=True)

m.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, z0, z1, pane_at, inner, mullions=1):
    def box(u0, u1, w0, w1, deep=0.04, at=pane_at):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, IRON_T, WHITE)

    box(a0, a1, z0, z0 + 0.05)
    box(a0, a1, z1 - 0.05, z1)
    box(a0, a0 + 0.05, z0, z1)
    box(a1 - 0.05, a1, z0, z1)
    for i in range(1, mullions + 1):
        um = a0 + (a1 - a0) * i / (mullions + 1)
        box(um - 0.022, um + 0.022, z0, z1, deep=0.03)
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (-1, 0, 0) if axis == 0 else (0, 1, 0)
    glass.mesh.face(q, normal, 'a51_glass', (212, 222, 228), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    low, high = [0, 0, z0 - 0.04], [0, 0, z0 + 0.01]
    low[axis], high[axis] = sorted((inner, inner + (-0.08 if axis == 0 else 0.08)))
    low[1 - axis], high[1 - axis] = a0 - 0.05, a1 + 0.05
    frames.mesh.box(low, high, WALNUT_T, WHITE)


build_window(0, WIN_E[0], WIN_E[1], WIN_E[2], WIN_E[3], EAST_GLASS, X1, mullions=1)
build_window(1, WIN_S1[0], WIN_S1[1], SILL_S, HEAD_S, SOUTH_GLASS, Y0, mullions=2)
build_window(1, WIN_S2[0], WIN_S2[1], SILL_S, HEAD_S, SOUTH_GLASS, Y0, mullions=2)

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging doors (hinges overlap the narrowed openings by 3.0 cm left/right, 3.5 cm top!)
door_main_a = p.door('portal', (9.90, -0.955, F), 90)
door_main_b = p.door('portal', (9.90, 0.955, F), 270)
door_side = p.door('steel', (9.90, DOOR_SIDE_Y, F), 90)


def ext_sign_box(tex_name, at_y, z_bot, width, height):
    _sd = 0.04
    _sv = np.array([
        [_sd, -width / 2, z_bot], [_sd, width / 2, z_bot], [_sd, width / 2, z_bot + height], [_sd, -width / 2, z_bot + height],
        [-0.005, -width / 2, z_bot], [-0.005, width / 2, z_bot], [-0.005, width / 2, z_bot + height], [-0.005, -width / 2, z_bot + height],
    ], float)
    _st = np.array([[0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
    _smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
    _suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [1, 1], [0, 1], [0, 0], [1, 0]], float)
    _sn = np.array([[1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0]], float)
    _sday = np.full((8, 4), 255, np.uint8)
    _smats = [
        dff.material(tex_name, (255, 255, 255, 255), (1.0, 0.0, 1.0)),
        dff.material(WALNUT_T, (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    ]
    p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (OUT_X1, at_y, F))


ext_sign_box(EXT_SIGN_T, 0.0, 2.22, 2.48, 0.62)
ext_sign_box(STAGE_SIGN_T, 5.00, 2.22, 1.32, 0.33)

# ---------------------------------------------------------------------------------------------------- cut vegasnfrates05
# Cut collision DOWN to -4.05 (below the -3.992 container floor edge, above the -4.10 yard!)
ROOM_VIS = ((X0 - 0.02, Y0 - 0.02, -3.99), (X1 + 0.02, Y1 + 0.02, 0.005))
ROOM_COL = ((X0 - 0.02, Y0 - 0.02, -4.05), (X1 + 0.02, Y1 + 0.02, 0.005))
VIS_HOLES = [
    ((X1 - 0.01, DOOR_MAIN[0], F - 0.05), (OUT_X1 + 0.03, DOOR_MAIN[1], DOOR_MAIN[2])),
    ((X1 - 0.01, DOOR_SIDE[0], F - 0.05), (OUT_X1 + 0.03, DOOR_SIDE[1], DOOR_SIDE[2])),
    ((X1 - 0.01, WIN_E[0], WIN_E[2]), (OUT_X1 + 0.03, WIN_E[1], WIN_E[3])),
    ((WIN_S1[0], OUT_Y0 - 0.03, SILL_S), (WIN_S1[1], Y0 + 0.01, HEAD_S)),
    ((WIN_S2[0], OUT_Y0 - 0.03, SILL_S), (WIN_S2[1], Y0 + 0.01, HEAD_S)),
]
COL_HOLES = [
    ((X1 - 0.05, DOOR_MAIN[0], YARD), (OUT_X1 + 0.15, DOOR_MAIN[1], DOOR_MAIN[2] + 0.02)),
    ((X1 - 0.05, DOOR_SIDE[0], YARD), (OUT_X1 + 0.15, DOOR_SIDE[1], DOOR_SIDE[2] + 0.02)),
    ((X1 - 0.05, WIN_E[0], WIN_E[2]), (OUT_X1 + 0.15, WIN_E[1], WIN_E[3])),
    ((WIN_S1[0], OUT_Y0 - 0.15, SILL_S), (WIN_S1[1], Y0 + 0.05, HEAD_S)),
    ((WIN_S2[0], OUT_Y0 - 0.15, SILL_S), (WIN_S2[1], Y0 + 0.05, HEAD_S)),
]

parts = []
for q in B.parts:
    q = cut.part(q, *ROOM_VIS, **p.in_building(B))
    for low, high in VIS_HOLES:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

parts.append(cut.frame((X1, DOOR_MAIN[0], F - 0.05), (OUT_X1, DOOR_MAIN[1], DOOR_MAIN[2]), 0, 'frate64_blue', uv=0.5))
parts.append(cut.frame((X1, DOOR_SIDE[0], F - 0.05), (OUT_X1, DOOR_SIDE[1], DOOR_SIDE[2]), 0, 'frate64_red', uv=0.5))
parts.append(cut.frame((X1, WIN_E[0], WIN_E[2]), (OUT_X1, WIN_E[1], WIN_E[3]), 0, 'frate64_red', uv=0.5))
parts.append(cut.frame((WIN_S1[0], OUT_Y0, SILL_S), (WIN_S1[1], Y0, HEAD_S), 1, 'frate64_blue', uv=0.5))
parts.append(cut.frame((WIN_S2[0], OUT_Y0, SILL_S), (WIN_S2[1], Y0, HEAD_S), 1, 'frate64_blue', uv=0.5))

solid = cut.collision(B.collision, *ROOM_COL, **p.in_building(B))
for low, high in COL_HOLES:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# Remove the two yard vertical-plane occluders that can hide our containers from the road
p.map_lines.append('NoOccluder=1055.41, 2078.9, -0.199102')
p.map_lines.append('NoOccluder=1055.41, 2124.84, -0.199102')

# ---------------------------------------------------------------------------------------------------- acoustics: egg boxes & thick curtains
ac = sets.Set(p, 'acoustics', (0, 0, 0), 270, 0)
am = ac.mesh


def sorted_pair(a, b):
    return (min(a[0], b[0]), min(a[1], b[1]), min(a[2], b[2])), (max(a[0], b[0]), max(a[1], b[1]), max(a[2], b[2]))


def egg_panel(axis, at, u0, u1, z0, z1, facing, depth=0.055):
    v0, v1 = sorted((at, at + depth * facing))
    low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
    am.box(low, high, EGG_T, WHITE, skip='Z')
    for zz in (z0, z1 - 0.025):
        tl, th = ((v0, u0, zz), (v1 - 0.01 * facing, u1, zz + 0.025)) if axis == 0 else ((u0, v0, zz), (u1, v1 - 0.01 * facing, zz + 0.025))
        am.box(*sorted_pair(tl, th), WALNUT_T, WHITE, skip='Z' if zz > z0 else '')


def curtain(axis, at, u0, u1, z0, z1, facing, rod=True, pleats=7):
    span = u1 - u0
    depth = 0.09
    if rod:
        r0 = (at + 0.07 * facing, u0 - 0.08, z1 + 0.04) if axis == 0 else (u0 - 0.08, at + 0.07 * facing, z1 + 0.04)
        r1 = (at + 0.07 * facing, u1 + 0.08, z1 + 0.04) if axis == 0 else (u1 + 0.08, at + 0.07 * facing, z1 + 0.04)
        am.rod(r0, r1, 0.018, IRON_T, WHITE, sides=6)
        for bu in (u0 - 0.04, u1 + 0.04):
            bl = (at, bu - 0.015, z1 + 0.02) if axis == 0 else (bu - 0.015, at, z1 + 0.02)
            bh = (at + 0.08 * facing, bu + 0.015, z1 + 0.06) if axis == 0 else (bu + 0.015, at + 0.08 * facing, z1 + 0.06)
            am.box(*sorted_pair(bl, bh), IRON_T, WHITE)
    step = span / max(pleats, 2)
    for i in range(pleats):
        pu0, pu1 = u0 + i * step, u0 + (i + 1) * step
        off = 0.03 + 0.055 * (i % 2)
        v0, v1 = sorted((at + 0.02 * facing, at + (depth + off * 0.5) * facing))
        low, high = ((v0, pu0, z0), (v1, pu1, z1)) if axis == 0 else ((pu0, v0, z0), (pu1, v1, z1))
        col = WHITE if i % 2 == 0 else (200, 180, 184)
        am.box(low, high, CURTAIN_T, col, skip='Z')


# West back wall behind drum riser
curtain(0, X0, 0.15, 5.15, F + 0.04, F + 3.25, 1, rod=True, pleats=18)
for y_a, y_b in ((-2.05, -0.20), (5.45, 7.05)):
    egg_panel(0, X0, y_a, y_b, F + 0.90, F + 2.95, 1)

# North solid wall (leave space under x=7.95..9.45 for the readable noticeboard!)
for x_a, x_b, z_lo in ((0.60, 2.25, F + 1.35), (2.45, 4.95, F + 1.35), (5.20, 7.65, F + 1.35), (7.95, 9.45, F + 2.15)):
    egg_panel(1, Y1, x_a, x_b, z_lo, F + 3.15, -1)
curtain(1, Y1, 8.95, 9.65, F + 0.04, F + 3.20, -1, rod=True, pleats=4)

# South window wall
curtain(1, Y0, 2.02, 2.56, F + 0.04, F + 3.05, 1, rod=False, pleats=4)
curtain(1, Y0, 4.74, 5.26, F + 0.04, F + 3.05, 1, rod=False, pleats=4)
curtain(1, Y0, 5.56, 6.06, F + 0.04, F + 3.05, 1, rod=False, pleats=4)
curtain(1, Y0, 8.24, 8.76, F + 0.04, F + 3.05, 1, rod=False, pleats=4)
am.rod((1.95, Y0 + 0.07, F + 3.09), (5.34, Y0 + 0.07, F + 3.09), 0.018, IRON_T, WHITE, sides=6)
am.rod((5.48, Y0 + 0.07, F + 3.09), (8.84, Y0 + 0.07, F + 3.09), 0.018, IRON_T, WHITE, sides=6)
egg_panel(1, Y0, 0.55, 1.85, F + 1.05, F + 2.95, 1)

# East wall
egg_panel(0, X1, -2.05, -1.15, F + 1.05, F + 2.95, -1)
egg_panel(0, X1, 1.15, 2.40, F + 1.10, F + 2.95, -1)
egg_panel(0, X1, 5.80, 7.05, F + 1.10, F + 2.95, -1)
curtain(0, X1, 2.42, 2.80, F + 0.85, F + 2.75, -1, rod=False, pleats=3)
curtain(0, X1, 4.20, 4.46, F + 0.85, F + 2.75, -1, rod=False, pleats=3)
am.rod((X1 - 0.07, 2.38, F + 2.79), (X1 - 0.07, 4.50, F + 2.79), 0.016, IRON_T, WHITE, sides=6)

ac.mesh.make()

# ---------------------------------------------------------------------------------------------------- taped floor marks & cables
COND_X, COND_Y = 5.45, 2.35
ARC_R = 2.48
CHAIR_ANGLES = (92, 118, 144, 216, 242, 268)

tape = sets.Set(p, 'floor tape', (0, 0, 0), 270, 0)
tm = tape.mesh
TZ = F + 0.005


def tape_strip(a, b, width=0.055, tex=TAPE_W_T):
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = max(math.hypot(dx, dy), 1e-5)
    nx, ny = -dy / ln * width / 2, dx / ln * width / 2
    tm.face([(a[0] - nx, a[1] - ny, TZ), (b[0] - nx, b[1] - ny, TZ),
             (b[0] + nx, b[1] + ny, TZ), (a[0] + nx, a[1] + ny, TZ)], (0, 0, 1), tex, WHITE, light=1.0)


def tape_x(cx, cy, arm=0.22, width=0.048, tex=TAPE_Y_T):
    tape_strip((cx - arm, cy - arm), (cx + arm, cy + arm), width, tex)
    tape_strip((cx - arm, cy + arm), (cx + arm, cy - arm), width, tex)


for deg in range(88, 272, 9):
    a0, a1 = math.radians(deg), math.radians(deg + 7)
    tape_strip((COND_X + (ARC_R - 0.56) * math.cos(a0), COND_Y + (ARC_R - 0.56) * math.sin(a0)),
               (COND_X + (ARC_R - 0.56) * math.cos(a1), COND_Y + (ARC_R - 0.56) * math.sin(a1)),
               width=0.045, tex=TAPE_W_T)

for deg in CHAIR_ANGLES:
    a = math.radians(deg)
    tape_x(COND_X + ARC_R * math.cos(a), COND_Y + ARC_R * math.sin(a), arm=0.20, width=0.045, tex=TAPE_Y_T)
tape_x(COND_X, COND_Y, arm=0.28, width=0.055, tex=TAPE_R_T)
tape_x(2.65, 0.35, arm=0.22, width=0.045, tex=TAPE_B_T)

# Taped-down black XLR mic cable running from drum riser to north-west amp
cable_pts = [(1.55, 3.65), (1.55, 4.75), (1.35, 5.20), (0.95, 5.20)]
for p0, p1 in zip(cable_pts, cable_pts[1:]):
    tm.rod((p0[0], p0[1], F + 0.012), (p1[0], p1[1], F + 0.012), 0.011, IRON_T, WHITE, sides=5)
for tx, ty in ((1.55, 4.25), (1.46, 4.96), (1.16, 5.20)):
    tape_strip((tx - 0.09, ty), (tx + 0.09, ty), width=0.05, tex=IRON_T)

# Dark rubber doormat inside main double door
tm.box((9.05, -0.78, F), (9.74, 0.78, F + 0.012), DRUM_RUG_T, WHITE)
tm.make()

# ---------------------------------------------------------------------------------------------------- drum riser & 5-piece kit
riser = sets.Set(p, 'drum riser', (0, 0, F), 270, 10)
rm = riser.mesh
RX0, RX1, RY0, RY1, RZ = 0.55, 2.35, 1.25, 3.55, 0.40
DRUM_CY = 2.40
rm.box((RX0, RY0, 0.0), (RX1, RY1, RZ - 0.03), IRON_T, WHITE)
rm.box((RX0 - 0.01, RY0 - 0.01, RZ - 0.03), (RX1 + 0.01, RY1 + 0.01, RZ), DRUM_RUG_T, WHITE)
rm.box((RX1 - 0.005, RY0, RZ - 0.08), (RX1 + 0.018, RY1, RZ), HAZ_T, WHITE, fit=True)
rm.box((1.55, RY0 - 0.34, 0.0), (2.25, RY0, 0.20), IRON_T, WHITE, solid=True)

# 5-piece burgundy & chrome drum kit
rm.rod((1.50, DRUM_CY, RZ + 0.33), (1.98, DRUM_CY, RZ + 0.33), 0.31, BURG_T, WHITE, sides=16)
rm.rod((1.49, DRUM_CY, RZ + 0.33), (1.52, DRUM_CY, RZ + 0.33), 0.325, CHROME_T, WHITE, sides=16)
rm.rod((1.96, DRUM_CY, RZ + 0.33), (1.99, DRUM_CY, RZ + 0.33), 0.325, CHROME_T, WHITE, sides=16)
_bc = [(1.995, DRUM_CY + 0.30 * math.cos(a), RZ + 0.33 + 0.30 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
_buv = [(0.5 + 0.49 * math.cos(a), 0.5 - 0.49 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
rm.face(_bc, (1, 0, 0), DRUMHEAD_T, WHITE, uv=_buv, light=1.0)
for dy in (-0.28, 0.28):
    rm.rod((1.88, DRUM_CY + dy, RZ + 0.24), (2.06, DRUM_CY + dy * 1.35, RZ), 0.012, CHROME_T, WHITE, sides=6)

# Snare
rm.rod((1.42, DRUM_CY - 0.40, RZ + 0.58), (1.42, DRUM_CY - 0.40, RZ + 0.72), 0.175, CHROME_T, WHITE, sides=12)
rm.rod((1.42, DRUM_CY - 0.40, RZ + 0.72), (1.42, DRUM_CY - 0.40, RZ + 0.73), 0.168, IVORY_T, WHITE, sides=12)
rm.rod((1.42, DRUM_CY - 0.40, RZ + 0.08), (1.42, DRUM_CY - 0.40, RZ + 0.58), 0.016, CHROME_T, WHITE, sides=6)
for ang in (0, 120, 240):
    ar = math.radians(ang)
    rm.rod((1.42, DRUM_CY - 0.40, RZ + 0.16), (1.42 + 0.22 * math.cos(ar), DRUM_CY - 0.40 + 0.22 * math.sin(ar), RZ), 0.012, CHROME_T, WHITE, sides=5)

# Rack toms
for ty, tr in ((DRUM_CY - 0.18, 0.155), (DRUM_CY + 0.18, 0.175)):
    rm.rod((1.74, ty, RZ + 0.72), (1.74, ty, RZ + 0.90), tr, BURG_T, WHITE, sides=12)
    rm.rod((1.74, ty, RZ + 0.90), (1.74, ty, RZ + 0.915), tr + 0.008, CHROME_T, WHITE, sides=12)
    rm.rod((1.74, ty, RZ + 0.62), (1.74, ty, RZ + 0.72), 0.012, CHROME_T, WHITE, sides=5)

# Floor tom
rm.rod((1.48, DRUM_CY + 0.48, RZ + 0.18), (1.48, DRUM_CY + 0.48, RZ + 0.58), 0.21, BURG_T, WHITE, sides=12)
rm.rod((1.48, DRUM_CY + 0.48, RZ + 0.58), (1.48, DRUM_CY + 0.48, RZ + 0.595), 0.218, CHROME_T, WHITE, sides=12)
for ang in (0, 120, 240):
    ar = math.radians(ang)
    rm.rod((1.48 + 0.20 * math.cos(ar), DRUM_CY + 0.48 + 0.20 * math.sin(ar), RZ),
           (1.48 + 0.20 * math.cos(ar), DRUM_CY + 0.48 + 0.20 * math.sin(ar), RZ + 0.30), 0.010, CHROME_T, WHITE, sides=5)

# Hi-hat + Ride + 2 Crash cymbals
for cx, cy, ch, cr, pair in (
    (1.52, DRUM_CY - 0.72, 0.96, 0.18, True),
    (1.88, DRUM_CY + 0.64, 1.18, 0.26, False),
    (1.94, DRUM_CY - 0.62, 1.38, 0.22, False),
    (1.86, DRUM_CY + 0.26, 1.48, 0.21, False),
):
    rm.rod((cx, cy, RZ), (cx, cy, RZ + ch + 0.05), 0.012, CHROME_T, WHITE, sides=6)
    for ang in (30, 150, 270):
        ar = math.radians(ang)
        rm.rod((cx, cy, RZ + 0.22), (cx + 0.22 * math.cos(ar), cy + 0.22 * math.sin(ar), RZ), 0.010, CHROME_T, WHITE, sides=5)
    rm.rod((cx, cy, RZ + ch), (cx, cy, RZ + ch + 0.016), cr, BRASS_T, WHITE, sides=14, end_radius=cr * 0.25)
    if pair:
        rm.rod((cx, cy, RZ + ch - 0.03), (cx, cy, RZ + ch - 0.016), cr, BRASS_T, WHITE, sides=14)

# Drummer's round black leather throne
rm.rod((1.02, DRUM_CY, RZ + 0.48), (1.02, DRUM_CY, RZ + 0.56), 0.175, CASE_T, WHITE, sides=12)
rm.rod((1.02, DRUM_CY, RZ + 0.06), (1.02, DRUM_CY, RZ + 0.48), 0.022, CHROME_T, WHITE, sides=6)
for ang in (0, 120, 240):
    ar = math.radians(ang)
    rm.rod((1.02, DRUM_CY, RZ + 0.18), (1.02 + 0.24 * math.cos(ar), DRUM_CY + 0.24 * math.sin(ar), RZ), 0.013, CHROME_T, WHITE, sides=5)

rm.solid((RX0 - 0.02, RY0 - 0.02, 0.0), (RX1 + 0.02, RY1 + 0.02, RZ))
rm.solid((1.02, RY0 + 0.35, RZ), (2.05, RY1 - 0.35, RZ + 1.25))
riser.occupies((RX0 - 0.04, RY0 - 0.36, 0.0), (RX1 + 0.04, RY1 + 0.04, 1.95))
rm.make()

# ---------------------------------------------------------------------------------------------------- half-circle chairs & music stands
def orchestra_chair(cx, cy, facing_deg, seed=0):
    s = sets.Set(p, 'orch chair %d' % seed, (cx, cy, F), 270, seed)
    ch = s.mesh
    a = math.radians(facing_deg)
    ca, sa = math.cos(a), math.sin(a)
    def pt(fwd, right, z):
        return (fwd * ca - right * sa, fwd * sa + right * ca, z)
    for fx, rx in ((0.18, -0.20), (0.18, 0.20), (-0.19, -0.20), (-0.19, 0.20)):
        ch.rod(pt(fx, rx, 0.0), pt(fx, rx, 0.45), 0.014, IRON_T, WHITE, sides=6)
    for rx in (-0.20, 0.20):
        ch.rod(pt(-0.19, rx, 0.45), pt(-0.23, rx, 0.84), 0.014, IRON_T, WHITE, sides=6)
    def ob(f0, f1, r0, r1, z0, z1, tex):
        q = [pt(f0, r0, z0), pt(f1, r0, z0), pt(f1, r1, z0), pt(f0, r1, z0),
             pt(f0, r0, z1), pt(f1, r0, z1), pt(f1, r1, z1), pt(f0, r1, z1)]
        for idx, nrm in (
            ((4, 5, 6, 7), (0, 0, 1)), ((0, 3, 2, 1), (0, 0, -1)),
            ((1, 2, 6, 5), (ca, sa, 0)), ((3, 0, 4, 7), (-ca, -sa, 0)),
            ((2, 3, 7, 6), (-sa, ca, 0)), ((0, 1, 5, 4), (sa, -ca, 0)),
        ):
            ch.face([q[k] for k in idx], nrm, tex, WHITE)
    ob(-0.21, 0.21, -0.22, 0.22, 0.42, 0.48, BURG_T)
    ob(-0.25, -0.19, -0.21, 0.21, 0.62, 0.84, BURG_T)
    ch.solid((-0.24, -0.24, 0.0), (0.24, 0.24, 0.84))
    s.occupies((-0.26, -0.26, 0.0), (0.26, 0.26, 0.90))
    ch.make()


def music_stand(cx, cy, facing_deg, wide=False, seed=0):
    s = sets.Set(p, 'music stand %d' % seed, (cx, cy, F), 270, seed)
    ms = s.mesh
    a = math.radians(facing_deg)
    ca, sa = math.cos(a), math.sin(a)
    def pt(fwd, right, z):
        return (fwd * ca - right * sa, fwd * sa + right * ca, z)
    ms.rod((0, 0, 0.14), (0, 0, 1.02 if not wide else 1.08), 0.015, IRON_T, WHITE, sides=6)
    for ang in (0, 120, 240):
        ar = math.radians(ang + facing_deg)
        ms.rod((0, 0, 0.20), (0.22 * math.cos(ar), 0.22 * math.sin(ar), 0.0), 0.011, IRON_T, WHITE, sides=5)
    w = 0.34 if wide else 0.24
    h = 0.38 if wide else 0.30
    z_bot = 0.96 if wide else 0.90
    p00, p10 = pt(-0.04, -w, z_bot), pt(-0.04, w, z_bot)
    p11, p01 = pt(0.08, w, z_bot + h), pt(0.08, -w, z_bot + h)
    desk_tex = WALNUT_T if wide else IRON_T
    ms.face([p00, p10, p11, p01], (ca, sa, 0.3), desk_tex, WHITE)
    ms.face([p10, p00, p01, p11], (-ca, -sa, -0.3), desk_tex, WHITE)
    s00, s10 = pt(-0.025, -w * 0.86, z_bot + 0.03), pt(-0.025, w * 0.86, z_bot + 0.03)
    s11, s01 = pt(0.086, w * 0.86, z_bot + h - 0.03), pt(0.086, -w * 0.86, z_bot + h - 0.03)
    ms.face([s00, s10, s11, s01], (ca, sa, 0.3), SHEET_T, WHITE, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
    ms.rod(pt(-0.05, -w, z_bot), pt(-0.05, w, z_bot), 0.015, IRON_T, WHITE, sides=4)
    if wide:
        ms.rod(pt(-0.01, -0.05, z_bot + 0.02), pt(-0.01, 0.28, z_bot + 0.02), 0.008, IVORY_T, WHITE, sides=6)
    ms.solid((-0.18, -0.18, 0.0), (0.18, 0.18, 1.15))
    s.occupies((-0.24, -0.24, 0.0), (0.24, 0.24, 1.35))
    ms.make()


for i, deg in enumerate(CHAIR_ANGLES):
    a = math.radians(deg)
    cx, cy = COND_X + ARC_R * math.cos(a), COND_Y + ARC_R * math.sin(a)
    sx, sy = COND_X + (ARC_R - 0.64) * math.cos(a), COND_Y + (ARC_R - 0.64) * math.sin(a)
    to_cond = (deg + 180) % 360
    orchestra_chair(cx, cy, to_cond, seed=100 + i)
    music_stand(sx, sy, deg, wide=False, seed=110 + i)

# Conductor's tall walnut-and-burgundy stool & wide full-score stand
cond = sets.Set(p, 'conductor stool', (COND_X, COND_Y, F), 270, 120)
cm = cond.mesh
cm.rod((0, 0, 0.65), (0, 0, 0.72), 0.20, BURG_T, WHITE, sides=14)
cm.rod((0, 0, 0.63), (0, 0, 0.65), 0.205, WALNUT_T, WHITE, sides=14)
for ang in (45, 135, 225, 315):
    ar = math.radians(ang)
    cm.rod((0.14 * math.cos(ar), 0.14 * math.sin(ar), 0.64), (0.24 * math.cos(ar), 0.24 * math.sin(ar), 0.0), 0.018, WALNUT_T, WHITE, sides=6)
for i in range(12):
    a0, a1 = 2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12
    cm.rod((0.20 * math.cos(a0), 0.20 * math.sin(a0), 0.24), (0.20 * math.cos(a1), 0.20 * math.sin(a1), 0.24), 0.012, BRASS_T, WHITE, sides=6)
cm.solid((-0.24, -0.24, 0.0), (0.24, 0.24, 0.72))
cond.occupies((-0.28, -0.28, 0.0), (0.28, 0.28, 0.80))
cm.make()

music_stand(COND_X - 0.72, COND_Y, 0, wide=True, seed=121)

# ---------------------------------------------------------------------------------------------------- sleek closed 3D upright double bass
bass = sets.Set(p, 'upright bass', (2.65, 0.35, F), 270, 130)
bm = bass.mesh
# Steel A-frame stand
for dy in (-0.22, 0.22):
    bm.rod((-0.24, dy, 0.0), (0.04, dy * 0.60, 0.48), 0.016, IRON_T, WHITE, sides=5)
bm.rod((-0.24, -0.22, 0.10), (-0.24, 0.22, 0.10), 0.013, IRON_T, WHITE, sides=5)
# Steel endpin resting on wood floor
bm.rod((0, 0.0, 0.0), (0, 0.0, 0.28), 0.008, CHROME_T, WHITE, sides=6)

# Closed thin-profile hourglass body (depth only 0.20 m: x = -0.10 .. +0.10!)
# Lower bout, waist (with ONE crisp pair of f-holes!), upper bout
bm.box((-0.10, -0.29, 0.28), (0.10, 0.29, 0.68), MAHOG_T, WHITE, faces={'X': dict(texture=SPRUCE_T, colour=WHITE, fit=True)})
bm.box((-0.10, -0.19, 0.68), (0.10, 0.19, 0.94), MAHOG_T, WHITE, faces={'X': dict(texture=BASS_T, colour=WHITE, fit=True)})
bm.box((-0.10, -0.24, 0.94), (0.10, 0.24, 1.32), MAHOG_T, WHITE, faces={'X': dict(texture=SPRUCE_T, colour=WHITE, fit=True)})
# Rounded top/bottom shoulders slightly recessed for true acoustic silhouette
bm.box((-0.095, -0.22, 0.22), (0.095, 0.22, 0.28), MAHOG_T, WHITE)
bm.box((-0.095, -0.17, 1.32), (0.095, 0.17, 1.38), MAHOG_T, WHITE)

# Ebony tailpiece, maple bridge, neck, fingerboard, scroll pegbox & tuning pegs
bm.box((0.10, -0.055, 0.34), (0.135, 0.055, 0.62), IRON_T, WHITE)
bm.box((0.10, -0.075, 0.72), (0.155, 0.075, 0.755), IVORY_T, WHITE)
bm.box((-0.05, -0.035, 1.36), (0.08, 0.035, 1.72), MAHOG_T, WHITE)
bm.box((0.08, -0.042, 0.92), (0.13, 0.042, 1.72), IRON_T, WHITE)
bm.box((-0.06, -0.045, 1.72), (0.07, 0.045, 1.96), WALNUT_T, WHITE)
for pz in (1.76, 1.86):
    bm.rod((0.0, -0.085, pz), (0.0, 0.085, pz), 0.011, IRON_T, WHITE, sides=5)
# 4 gleaming steel strings
for sy in (-0.03, -0.01, 0.01, 0.03):
    bm.rod((0.142, sy, 0.36), (0.142, sy, 1.72), 0.0035, CHROME_T, WHITE, sides=4)
# Bow leaning neatly beside the bass
bm.rod((0.12, 0.34, 0.0), (0.04, 0.25, 0.74), 0.009, MAHOG_T, WHITE, sides=5)
bm.rod((0.135, 0.355, 0.02), (0.055, 0.265, 0.72), 0.0045, IVORY_T, WHITE, sides=4)
bm.solid((-0.26, -0.32, 0.0), (0.20, 0.36, 1.96))
bass.occupies((-0.30, -0.35, 0.0), (0.25, 0.40, 2.00))
bm.make()

# ---------------------------------------------------------------------------------------------------- brass instruments in open velvet cases
cases = sets.Set(p, 'brass cases', (0, 0, F), 270, 140)
km = cases.mesh
# Tall walnut north case bench (height 0.54 m so brass pops clearly in inside_1!)
km.box((2.25, 6.32, 0.48), (5.00, 7.22, 0.54), OAK_DARK_T, WHITE)
for lx in (2.34, 4.82):
    for ly in (6.40, 7.06):
        km.box((lx, ly, 0.0), (lx + 0.08, ly + 0.08, 0.48), WALNUT_T, WHITE)
km.box((2.38, 6.48, 0.16), (4.86, 7.06, 0.20), WALNUT_T, WHITE)


def open_case(cx, cy, z, w, d, vel_tex=BURG_T, kind='trumpet'):
    h_bot, h_lid = 0.11, 0.38
    km.box((cx - w / 2, cy - d / 2, z), (cx + w / 2, cy + d / 2, z + h_bot), CASE_T, WHITE)
    km.box((cx - w / 2 + 0.025, cy - d / 2 + 0.025, z + h_bot - 0.02), (cx + w / 2 - 0.025, cy + d / 2 - 0.025, z + h_bot + 0.01), vel_tex, WHITE)
    km.box((cx - w / 2, cy + d / 2 - 0.04, z + h_bot), (cx + w / 2, cy + d / 2 + 0.04, z + h_bot + h_lid), CASE_T, WHITE)
    km.box((cx - w / 2 + 0.025, cy + d / 2 - 0.052, z + h_bot + 0.02), (cx + w / 2 - 0.025, cy + d / 2 - 0.04, z + h_bot + h_lid - 0.02), vel_tex, WHITE)
    for lx in (cx - w * 0.28, cx + w * 0.28):
        km.box((lx - 0.025, cy - d / 2 - 0.015, z + h_bot - 0.05), (lx + 0.025, cy - d / 2 + 0.01, z + h_bot), BRASS_T, WHITE)
    iz = z + h_bot + 0.045
    if kind == 'trumpet':
        km.rod((cx - 0.26, cy, iz), (cx + 0.14, cy, iz), 0.018, BRASS_T, WHITE, sides=8)
        km.rod((cx + 0.14, cy, iz), (cx + 0.26, cy, iz), 0.022, BRASS_T, WHITE, sides=10, end_radius=0.068)
        for vx in (-0.08, -0.04, 0.0):
            km.rod((cx + vx, cy, iz), (cx + vx, cy, iz + 0.075), 0.012, BRASS_T, WHITE, sides=6)
    elif kind == 'trombone':
        km.rod((cx - 0.42, cy - 0.06, iz), (cx + 0.36, cy - 0.06, iz), 0.016, BRASS_T, WHITE, sides=8)
        km.rod((cx - 0.42, cy + 0.04, iz), (cx + 0.28, cy + 0.04, iz), 0.018, BRASS_T, WHITE, sides=8)
        km.rod((cx + 0.28, cy + 0.04, iz), (cx + 0.44, cy + 0.04, iz), 0.024, BRASS_T, WHITE, sides=12, end_radius=0.095)
        km.rod((cx + 0.36, cy - 0.06, iz), (cx + 0.36, cy + 0.04, iz), 0.016, BRASS_T, WHITE, sides=6)
        km.rod((cx - 0.42, cy - 0.06, iz), (cx - 0.42, cy + 0.04, iz), 0.016, BRASS_T, WHITE, sides=6)
    elif kind == 'horn':
        for i in range(12):
            a0, a1 = 2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12
            km.rod((cx + 0.12 * math.cos(a0), cy + 0.12 * math.sin(a0), iz + 0.02),
                   (cx + 0.12 * math.cos(a1), cy + 0.12 * math.sin(a1), iz + 0.02), 0.020, BRASS_T, WHITE, sides=6)
        km.rod((cx + 0.10, cy - 0.06, iz + 0.02), (cx + 0.23, cy - 0.08, iz + 0.03), 0.028, BRASS_T, WHITE, sides=10, end_radius=0.11)


open_case(2.74, 6.76, 0.54, 0.72, 0.40, vel_tex=BURG_T, kind='trumpet')
open_case(3.74, 6.76, 0.54, 1.06, 0.44, vel_tex=GREEN_VEL_T, kind='trombone')
open_case(4.62, 6.76, 0.54, 0.62, 0.50, vel_tex=BURG_T, kind='horn')

# Open trumpet case resting on a proper 4-legged walnut bench stool near the south half-circle!
km.box((4.40, -1.65, 0.40), (5.20, -1.10, 0.46), OAK_DARK_T, WHITE)
for lx in (4.46, 5.08):
    for ly in (-1.59, -1.22):
        km.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.40), WALNUT_T, WHITE)
open_case(4.80, -1.38, 0.46, 0.66, 0.36, vel_tex=BURG_T, kind='trumpet')

# Full collision height covering the raised open lids!
km.solid((2.25, 6.32, 0.0), (5.00, 7.22, 1.05))
km.solid((4.40, -1.65, 0.0), (5.20, -1.10, 0.96))
cases.occupies((2.20, 6.28, 0.0), (5.05, 7.26, 1.10))
cases.occupies((4.36, -1.68, 0.0), (5.24, -1.06, 1.00))
km.make()

# ---------------------------------------------------------------------------------------------------- rolling tea trolley (south-east)
trolley = sets.Set(p, 'tea trolley', (7.35, -1.35, F), 270, 150)
trm = trolley.mesh
for lx in (-0.42, 0.42):
    for ly in (-0.24, 0.24):
        trm.rod((lx, ly - 0.015, 0.045), (lx, ly + 0.015, 0.045), 0.045, IRON_T, WHITE, sides=8)
        trm.rod((lx, ly, 0.07), (lx, ly, 0.78), 0.015, CHROME_T, WHITE, sides=6)
for sz in (0.24, 0.74):
    trm.box((-0.46, -0.28, sz), (0.46, 0.28, sz + 0.03), WALNUT_T, WHITE)
    trm.rod((-0.45, -0.27, sz + 0.08), (0.45, -0.27, sz + 0.08), 0.008, BRASS_T, WHITE, sides=5)
    trm.rod((-0.45, 0.27, sz + 0.08), (0.45, 0.27, sz + 0.08), 0.008, BRASS_T, WHITE, sides=5)
trm.rod((0.42, -0.24, 0.78), (0.50, -0.24, 0.88), 0.014, CHROME_T, WHITE, sides=6)
trm.rod((0.42, 0.24, 0.78), (0.50, 0.24, 0.88), 0.014, CHROME_T, WHITE, sides=6)
trm.rod((0.50, -0.24, 0.88), (0.50, 0.24, 0.88), 0.014, WALNUT_T, WHITE, sides=6)

trm.rod((-0.24, 0.04, 0.77), (-0.24, 0.04, 0.96), 0.095, CHROME_T, WHITE, sides=12)
trm.rod((-0.24, 0.04, 0.96), (-0.24, 0.04, 0.99), 0.035, IRON_T, WHITE, sides=8)
trm.rod((-0.14, 0.04, 0.83), (-0.09, 0.04, 0.82), 0.014, IRON_T, WHITE, sides=6)
trm.box((0.22, 0.08, 0.77), (0.36, 0.20, 0.92), BURG_T, WHITE)
trm.vessel((0.02, -0.10, 0.77), 0.075, 0.055, 0.008, 0.05, (238, 234, 224), (246, 244, 238))
trm.rod((0.20, -0.10, 0.77), (0.20, -0.10, 0.785), 0.115, IVORY_T, WHITE, sides=12)
for bx, by in ((0.16, -0.08), (0.23, -0.12), (0.22, -0.05)):
    trm.rod((bx, by, 0.785), (bx, by, 0.805), 0.032, BISCUIT_T, WHITE, sides=8)
trm.rod((-0.20, 0.0, 0.27), (-0.20, 0.0, 0.42), 0.08, CHROME_T, WHITE, sides=10)
trm.box((0.06, -0.14, 0.27), (0.34, 0.14, 0.36), IVORY_T, WHITE)
trm.solid((-0.48, -0.30, 0.0), (0.50, 0.30, 0.92))
trolley.occupies((-0.54, -0.34, 0.0), (0.56, 0.34, 1.02))
trm.make()

sets.cup(p, (7.35 + 0.02, -1.35 + 0.14, F + 0.77), 20, (242, 238, 226), mug=True, seed=151)
sets.cup(p, (7.35 - 0.04, -1.35 - 0.16, F + 0.77), 140, (132, 34, 38), mug=True, seed=152)
sets.cup(p, (7.35 + 0.36, -1.35 - 0.08, F + 0.77), 250, (228, 220, 198), mug=True, seed=153)

# ---------------------------------------------------------------------------------------------------- music librarian's desk & score cabinet
desk = sets.Set(p, 'librarian desk', (6.60, 5.82, F), 270, 160)
dm = desk.mesh
dm.box((-0.90, -0.36, 0.72), (0.90, 0.36, 0.76), OAK_DARK_T, WHITE)
dm.box((-0.88, -0.32, 0.0), (-0.40, 0.32, 0.72), WALNUT_T, WHITE)
dm.box((0.40, -0.32, 0.0), (0.88, 0.32, 0.72), WALNUT_T, WHITE)
for sx in (-0.64, 0.64):
    for dz in (0.18, 0.42, 0.62):
        dm.box((sx - 0.09, -0.335, dz - 0.015), (sx + 0.09, -0.32, dz + 0.015), BRASS_T, WHITE)
dm.box((-0.40, -0.30, 0.16), (0.40, -0.26, 0.72), WALNUT_T, WHITE)
for i in range(4):
    dm.box((-0.74 + i * 0.02, -0.10 + i * 0.015, 0.76 + i * 0.022), (-0.40 + i * 0.02, 0.18 + i * 0.015, 0.782 + i * 0.022), MANILA_T, WHITE)
dm.box((0.02, -0.20, 0.76), (0.28, 0.12, 0.778), OAK_DARK_T, WHITE)
dm.box((0.04, -0.18, 0.778), (0.26, 0.10, 0.785), IVORY_T, WHITE)
dm.rod((0.42, -0.18, 0.76), (0.42, -0.18, 0.81), 0.045, BRASS_T, WHITE, sides=10)
dm.solid((-0.90, -0.36, 0.0), (0.90, 0.36, 0.76))
desk.occupies((-0.94, -0.40, 0.0), (0.94, 0.40, 0.85))
dm.make()

sets.telephone(p, (7.18, 5.88, F + 0.76), 270, (42, 40, 44), seed=161)
sets.cup(p, (6.08, 5.95, F + 0.76), 40, (242, 236, 222), mug=True, seed=162)

cab = sets.Set(p, 'score cabinet', (6.60, Y1, F), 270, 165)
cbm = cab.mesh
# Open-front pigeonhole bookcase: thin back panel, side cheeks, shelves, dividers, colorful binders inside!
cbm.box((-0.92, -0.05, 0.0), (0.92, -0.01, 2.02), WALNUT_T, WHITE)
cbm.box((-0.92, -0.39, 0.0), (-0.87, -0.01, 2.02), WALNUT_T, WHITE)
cbm.box((0.87, -0.39, 0.0), (0.92, -0.01, 2.02), WALNUT_T, WHITE)
cbm.box((-0.92, -0.39, 0.0), (0.92, -0.01, 0.06), WALNUT_T, WHITE)
for sz in (0.40, 0.80, 1.20, 1.60, 1.98):
    cbm.box((-0.90, -0.39, sz), (0.90, -0.04, sz + 0.035), OAK_DARK_T, WHITE)
for dx in (-0.44, 0.0, 0.44):
    cbm.box((dx - 0.02, -0.37, 0.05), (dx + 0.02, -0.05, 1.98), WALNUT_T, WHITE)
frng = random.Random(165)
for row_z in (0.06, 0.435, 0.835, 1.235, 1.635):
    for bay_x in (-0.66, -0.22, 0.22, 0.66):
        btex = frng.choice((MANILA_T, BURG_T, NAVY_BIND_T, OAK_DARK_T))
        bh = frng.uniform(0.22, 0.31)
        cbm.box((bay_x - 0.16, -0.36, row_z), (bay_x + 0.16, -0.08, row_z + bh), btex, WHITE)
        # white spine label on each binder stack
        cbm.box((bay_x - 0.10, -0.368, row_z + bh * 0.45), (bay_x + 0.10, -0.36, row_z + bh * 0.68), IVORY_T, WHITE)
cbm.solid((-0.92, -0.39, 0.0), (0.92, 0.0, 2.02))
cab.occupies((-0.96, -0.42, 0.0), (0.96, 0.0, 2.06))
cbm.make()

# ---------------------------------------------------------------------------------------------------- corners & lived-in 1992 props
props = sets.Set(p, 'studio gear', (0, 0, F), 270, 170)
pm = props.mesh

# Stacked black road flight cases in north-west corner
pm.box((0.52, 5.95, 0.0), (1.42, 6.85, 0.68), CASE_T, WHITE)
pm.box((0.52, 5.95, 0.68), (1.42, 6.85, 0.71), CHROME_T, WHITE)
pm.box((0.52, 5.95, 0.0), (1.42, 6.85, 0.03), CHROME_T, WHITE)
pm.box((0.62, 6.08, 0.71), (1.30, 6.72, 1.18), CASE_T, WHITE)
pm.box((0.62, 6.08, 1.16), (1.30, 6.72, 1.19), CHROME_T, WHITE)
pm.solid((0.52, 5.95, 0.0), (1.42, 6.85, 1.19))

# Vintage stage monitor amp
pm.box((0.52, 4.78, 0.0), (1.02, 5.42, 0.56), CASE_T, WHITE)
pm.box((1.01, 4.83, 0.08), (1.03, 5.37, 0.42), DRUM_RUG_T, WHITE)
pm.box((0.96, 4.84, 0.46), (1.02, 5.36, 0.52), CHROME_T, WHITE)
pm.solid((0.52, 4.78, 0.0), (1.03, 5.42, 0.56))

# Walnut & brass coat stand near main door south corner
pm.rod((9.15, -1.65, 0.0), (9.15, -1.65, 1.72), 0.025, WALNUT_T, WHITE, sides=8)
for ang in (0, 90, 180, 270):
    ar = math.radians(ang)
    pm.rod((9.15, -1.65, 0.06), (9.15 + 0.24 * math.cos(ar), -1.65 + 0.24 * math.sin(ar), 0.0), 0.018, WALNUT_T, WHITE, sides=6)
    pm.rod((9.15, -1.65, 1.62), (9.15 + 0.14 * math.cos(ar), -1.65 + 0.14 * math.sin(ar), 1.68), 0.012, BRASS_T, WHITE, sides=5)
pm.solid((8.95, -1.85, 0.0), (9.35, -1.45, 1.72))

# Waste bin beside tea trolley
pm.rod((8.35, -1.82, 0.0), (8.35, -1.82, 0.46), 0.15, IRON_T, WHITE, sides=10, end_radius=0.17)
pm.solid((8.18, -1.99, 0.0), (8.52, -1.65, 0.46))

# Stack of 4 spare folding chairs tucked in north-east corner
for k in range(4):
    zk = k * 0.055
    pm.box((8.15, 6.45 + zk, 0.0), (8.65, 6.50 + zk, 0.82), BURG_T, WHITE)
    pm.rod((8.15, 6.47 + zk, 0.0), (8.15, 6.47 + zk, 0.86), 0.014, IRON_T, WHITE, sides=5)
    pm.rod((8.65, 6.47 + zk, 0.0), (8.65, 6.47 + zk, 0.86), 0.014, IRON_T, WHITE, sides=5)
pm.solid((8.12, 6.42, 0.0), (8.68, 6.72, 0.86))

# Side table near south-west corner with brass/aluminum trumpet mutes
pm.box((0.65, -1.85, 0.56), (1.35, -1.25, 0.60), OAK_DARK_T, WHITE)
for lx in (0.71, 1.25):
    for ly in (-1.79, -1.31):
        pm.box((lx, ly, 0.0), (lx + 0.04, ly + 0.04, 0.56), IRON_T, WHITE)
pm.rod((0.90, -1.55, 0.60), (0.90, -1.55, 0.72), 0.045, CHROME_T, WHITE, sides=8, end_radius=0.022)
pm.rod((1.12, -1.48, 0.60), (1.12, -1.48, 0.74), 0.055, BRASS_T, WHITE, sides=8, end_radius=0.020)
pm.solid((0.65, -1.85, 0.0), (1.35, -1.25, 0.74))

pm.make()

# ---------------------------------------------------------------------------------------------------- warm hanging lanterns
lanterns = sets.Set(p, 'hanging lanterns', (0, 0, 0), 270, 180)
lm = lanterns.mesh
LANTERN_PTS = [
    (2.10, DRUM_CY),
    (4.05, 4.10),
    (4.05, 0.60),
    (COND_X, COND_Y),
    (7.35, -1.10),
    (6.60, 5.65),
]
LZ = F + 2.82
for lx, ly in LANTERN_PTS:
    lm.rod((lx, ly, C - 0.06), (lx, ly, C), 0.075, IRON_T, WHITE, sides=8)
    lm.rod((lx, ly, LZ + 0.24), (lx, ly, C - 0.06), 0.012, IRON_T, WHITE, sides=6)
    lm.rod((lx, ly, LZ + 0.16), (lx, ly, LZ + 0.25), 0.21, BRASS_DK_T, WHITE, sides=4, end_radius=0.04)
    lm.box((lx - 0.11, ly - 0.11, LZ - 0.08), (lx + 0.11, ly + 0.11, LZ + 0.16), LANTERN_T, (255, 236, 178), light=1.65)
    for dx in (-0.118, 0.118):
        for dy in (-0.118, 0.118):
            lm.box((lx + dx - 0.01, ly + dy - 0.01, LZ - 0.09), (lx + dx + 0.01, ly + dy + 0.01, LZ + 0.16), IRON_T, WHITE)
    lm.rod((lx, ly, LZ - 0.11), (lx, ly, LZ - 0.08), 0.13, BRASS_DK_T, WHITE, sides=4)
lm.make()

# ---------------------------------------------------------------------------------------------------- noticeboard & vintage showbill poster
def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 190)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.02, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.05)
    s.mesh.make()


# Keep noticeboard clearly readable below the upper egg-box panel on the north wall
hang(8.42, Y1 - 0.015, F + 1.65, 270, NOTICE_T, 1.12, 0.56, 'noticeboard')
hang(X1 - 0.005, 1.78, F + 1.85, 180, POSTER_T, 0.58, 1.12, 'poster_e')
sets.picture(p, (X0, -1.15, F), 0, image=pictures.photo((2120, 1050, 38), (2060, 1340, 26), (384, 256), 220),
             width=0.92, height=0.62, z=1.72, mount=0.03, frame=(68, 44, 28))

# ---------------------------------------------------------------------------------------------------- people (1 librarian + 3 musicians + visiting musicians)
CLERK = (6.60, 6.46)
PAY = (6.60, 4.90)
# Keep ONLY Node1 outside the room! Exits sit straight south-east in the open yard,
# out of sight from EVERY inside node (blocked by X1 east wall & Y0 south wall between windows)!
NODES = [
    (12.20, 0.00),   # 1: outside main double door
    (8.75, 0.00),    # 2: just inside main double door
    (7.60, 2.25),    # 3: center-east lobby
    (6.60, 4.90),    # 4: music-library desk (Pay)
    (7.35, -0.35),   # 5: tea trolley spot
    (8.55, 5.00),    # 6: just inside red side door
    (7.00, 1.15),    # 7: open lobby facing conductor / half-circle
]
LINKS = '1-2,2-3,3-4,2-5,3-6,3-7'
EXITS = [(14.20, -10.50), (14.20, -12.00)]
SPOTS = [(4, 90), (5, 270), (7, 180), (6, 0)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y, z=F):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, z + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, YARD), *local(X1, Y1, C + 0.2))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.OrchestraLV]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.OrchestraLV]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,45
Clerk=221, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %.0f
''' % (
    box, ANGLE % 360, node(5.5, 2.5), *local(*CLERK, F + 1.0), turn(180),
    node(*EXITS[0], YARD), node(*EXITS[1], YARD),
    '\n'.join('Node%d=%s' % (i + 1, node(x, y, YARD if i == 0 else F)) for i, (x, y) in enumerate(NODES)),
    LINKS,
    '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)),
    turn(0),
)

CHAIR_2_A = math.radians(118)
SEAT_C = (COND_X + ARC_R * math.cos(CHAIR_2_A), COND_Y + ARC_R * math.sin(CHAIR_2_A))
CROWD = [
    (186, SEAT_C, (118 + 180) - 90, 'PED, SEAT_idle'),
    (93, (7.05, -0.78), 180, 'COP_AMBIENT, Coplook_loop'),
    (46, (3.65, 5.75), 0, 'COP_AMBIENT, Coplook_think'),
]
p.ini += '\n[Crowd.OrchestraLV]\nRadius=45\nCenter=%s\n' % node(5.5, 2.5) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(12.2, 0.0, YARD + 0.4)
p.opening((X1, DOOR_MAIN[0], F), (OUT_X1, DOOR_MAIN[1], DOOR_MAIN[2]), axis=0)
p.opening((X1, DOOR_SIDE[0], F), (OUT_X1, DOOR_SIDE[1], DOOR_SIDE[2]), axis=0)
p.opening((X1, WIN_E[0], WIN_E[2]), (OUT_X1, WIN_E[1], WIN_E[3]), axis=0)
p.opening((WIN_S1[0], OUT_Y0, SILL_S), (WIN_S1[1], Y0, HEAD_S), axis=1)
p.opening((WIN_S2[0], OUT_Y0, SILL_S), (WIN_S2[1], Y0, HEAD_S), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'main door inside': (8.75, 0.0),
    'side door inside': (8.65, 5.0),
    'conductor stool': (6.05, 2.35),
    'drum riser front': (2.75, DRUM_CY),
    'upright bass': (3.25, 0.35),
    'tea trolley': (7.35, -0.55),
    'brass cases bench': (3.65, 5.80),
    'librarian desk': PAY,
    'behind librarian desk': CLERK,
    'open case stool': (5.65, -1.35),
}.items()}

EYES = [local(*q) for q in (
    (8.6, 0.0, F + 1.65), (8.6, 5.0, F + 1.65), (6.5, 2.4, F + 1.65), (4.8, 2.4, F + 1.65),
    (3.2, 2.4, F + 1.65), (3.4, 0.6, F + 1.65), (3.6, 5.6, F + 1.65), (7.2, -0.4, F + 1.65),
    (6.6, 4.6, F + 1.65), (5.5, -1.0, F + 1.65), (2.2, 5.2, F + 1.65), (2.2, -1.0, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((21.5, 1.8, YARD + 2.3), (10.0, 2.4, YARD + 2.0), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((5.0, 2.5, 10.5), (5.0, 2.52, F), (1280, 800), 62, cut=B.position[2] + C - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((9.15, -0.35, F + 1.72), (2.10, 2.65, F + 1.15), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((1.95, 5.55, F + 1.72), (7.20, 0.25, F + 1.05), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    prog = Image.new('RGB', (1600, 900))
    for i, img in enumerate((front, above, inside_1, inside_2)):
        prog.paste(img.resize((800, 450), Image.Resampling.LANCZOS), (800 * (i % 2), 450 * (i // 2)))
    prog.save(os.path.join(folder, 'progress.png'))
    tmp = os.path.join(folder, 'tmp')
    os.makedirs(tmp, exist_ok=True)
    look((3.6, 4.6, F + 1.65), (3.8, 7.1, F + 0.72), (1000, 620), 68).save(os.path.join(tmp, 'detail_cases.png'))
    look((6.6, 3.6, F + 1.65), (7.0, 6.8, F + 1.10), (1000, 620), 70).save(os.path.join(tmp, 'detail_desk.png'))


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
