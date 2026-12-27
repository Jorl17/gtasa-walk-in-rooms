"""Canal House Surfboard Workshop in Verona Beach / Venice Canals, Los Santos (vencanhou01_lax).

A narrow 1992 canal house of a surfer who shapes boards: whitewashed horizontal board walls and beamed ceiling,
weathered sea-blue painted plank floors, a sunlit wrap-around corner window overlooking the canal yard,
a downstairs board-shaping workshop with a half-shaped polyurethane foam blank on sawhorse trestles, fine white foam dust
and shavings, spare blanks, resin tins and tools, finished surfboards hanging under the ceiling, a rope hammock,
shell collection, faded real Los Santos beach photographs, a dripping neoprene wetsuit on a hook with a drip tray,
and glowing pleated rice-paper globe lamps.

The front door (doorkb_1_256 recess) and all painted ground-floor windows (wrap-around corner window and back window)
are real, open, and cut cleanly to match the exterior of vencanhou01_lax.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

import cut
import dff
import life
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('CanalHouseLS', 'vencanhou01_lax', (656, -1693), 102380, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of vencanhou01_lax (rows: local +x -> world -y south, local +y -> world +x east, local -y -> world -x west street):
# Ground slopes under main wing from z_local = -3.217 (front) down to -3.649 (back).
# Grass right outside front door at y = -3.0 is -3.225.
F = -3.09                       # +12.7 cm above highest ground inside main wing, +13.5 cm step at front door
H = -0.47                       # 2.62 m ceiling height, safely under upper windows (-0.391) & above canopy (-0.789)

# Outer wall planes measured from vencanhou01_lax:
# Back (+y): 4.695 -> inner 4.56
# East (+x, tower wall): 2.938 -> inner 2.82
# Front (-y, main wall): -2.758 -> inner -2.62
# Door recess (-y, x=-1.023..1.961): -3.031 -> inner -2.90
# Corner window (-y: y=-2.062, x=-6.320..-2.414; -x: x=-6.320, y=-2.062..1.562)
# NW alcove (-x, y=1.562..4.695): -7.156 -> inner -7.02
Y_BACK = 4.56
X_EAST = 2.82
Y_FRONT = -2.62
Y_DOOR = -2.90
Y_WIN = -1.94
X_WIN = -6.20
X_NW = -7.02
Y_ALCOVE = 1.68                 # inner south wall of NW alcove (outer return at y=1.562)
X_RETURN = -2.28                # inner west wall of front door wing (outer return at x=-2.414)

# Front door opening (painted doorkb_1_256: x=[-0.266, 1.203], y=-3.031, z=[-4.055, -1.609])
DOOR_RAW = (-0.266, 1.203, -1.609)
DOOR_C = 0.47
DOOR_X0, DOOR_X1 = DOOR_C - 0.475, DOOR_C + 0.475   # 0.95 m exact fit for shop_narrow
DOOR_HEAD = F + 2.10                                # -1.04 m (2.10 m clear door height)

# Wrap-around corner window (mallextmid01: z=-3.500..-1.016)
CWIN_SILL = F + 0.06            # -3.08 (6 cm low curb keeps bottom crisp above floor)
CWIN_HEAD = -1.016
CWIN_X0, CWIN_X1 = -6.320, -2.414
CWIN_Y0, CWIN_Y1 = -2.062, 1.562

# Back window (mallextmid01: x=[-3.789, -2.281], y=4.695, z=[-3.281, -1.508])
BWIN_X0, BWIN_X1 = -3.789, -2.281
BWIN_SILL = F + 0.14            # -3.00 (neat low coastal sill above floor)
BWIN_HEAD = -1.508

# Interior partition walls (thickness 0.12 m)
PX = -1.00                      # vertical wall separating Living (west) & Entry/Workshop (east)
PX_W, PX_E = PX - 0.06, PX + 0.06
PY = 0.35                       # horizontal wall separating Entry (south) & Workshop (north)
PY_S, PY_N = PY - 0.06, PY + 0.06

# Wide open doorways (>= 1.35 m clear, no interior door leaves to collide)
LIVE_DOOR = (-1.62, -0.22, F + 2.12)
SHOP_DOOR = (-0.18, 1.22, F + 2.12)

# ---------------------------------------------------------------------------------------------------- fonts & colours
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


SEA_BLUE = (74, 120, 138)
TRIM_BLUE = (92, 138, 158)      # echoes exterior blue trim of vencanhou01_lax
WHITEWASH = (232, 228, 218)
CREAM = (242, 236, 222)
DRIFTWOOD = (154, 134, 110)
PINE = (188, 150, 102)
PINE_DARK = (118, 86, 56)
CORAL = (206, 104, 82)
MUSTARD = (212, 174, 78)
SEAFOAM = (124, 176, 168)
INK = (40, 44, 48)
DARK_NEOPRENE = (34, 38, 44)
STEEL = sets.STEEL

# ---------------------------------------------------------------------------------------------------- custom textures
# 1. Whitewashed horizontal boards (used full-height on walls -> airy coastal feel, zero wainscot split!)
rng = np.random.RandomState(201)
wb = np.zeros((256, 256, 3), dtype=float)
wb[:, :] = (230, 225, 214)
for row in range(8):
    y0, y1 = row * 32, (row + 1) * 32
    shade = rng.uniform(-7, 7)
    warm = rng.uniform(-3, 4)
    wb[y0:y1, :, 0] += shade + warm
    wb[y0:y1, :, 1] += shade + warm * 0.6
    wb[y0:y1, :, 2] += shade - warm * 0.4
    # subtle wood grain streaks showing through whitewash
    for _ in range(18):
        gy = y0 + rng.randint(2, 30)
        gx = rng.randint(0, 220)
        gl = rng.randint(20, 90)
        g_col = rng.uniform(-16, -6)
        wb[gy:gy + 1, gx:min(256, gx + gl)] += (g_col * 0.9, g_col * 1.0, g_col * 1.1)
    # plank shadow seam
    wb[y0:y0 + 2, :] -= 38
    wb[y1 - 1:y1, :] -= 18
wb += rng.normal(0, 3.0, (256, 256, 1))
WHITEWASH_T = p.texture('ch_whitewash', Image.fromarray(np.clip(wb, 0, 255).astype(np.uint8)), plain=True)

# 2. Whitewashed ceiling boards (slightly brighter, warm matte cream)
cb = np.clip(wb * 1.04 + 6, 0, 255)
CEIL_T = p.texture('ch_ceil', Image.fromarray(cb.astype(np.uint8)), plain=True)

# 3. Sea-blue painted wooden floor planks (weathered, scuffed, grain peeking through — NOT checked!)
rng_f = np.random.RandomState(202)
fl = np.zeros((256, 256, 3), dtype=float)
fl[:, :] = (82, 128, 146)
for col in range(8):
    x0, x1 = col * 32, (col + 1) * 32
    d_r = rng_f.uniform(-10, 10)
    d_g = rng_f.uniform(-10, 10)
    d_b = rng_f.uniform(-8, 12)
    fl[:, x0:x1, 0] += d_r
    fl[:, x0:x1, 1] += d_g
    fl[:, x0:x1, 2] += d_b
    # subtle worn wood streaks peeking through blue paint
    for _ in range(22):
        gx = x0 + rng_f.randint(2, 30)
        gy = rng_f.randint(0, 210)
        gl = rng_f.randint(25, 110)
        fl[gy:min(256, gy + gl), gx:gx + 1] += (rng_f.uniform(6, 18), rng_f.uniform(2, 10), rng_f.uniform(-8, 0))
    # plank seam
    fl[:, x0:x0 + 2] -= 28
    # occasional cross-butt joint
    jy = rng_f.randint(30, 220)
    fl[jy:jy + 2, x0:x1] -= 24
fl += rng_f.normal(0, 4.0, (256, 256, 1))
FLOOR_T = p.texture('ch_bluefloor', Image.fromarray(np.clip(fl, 0, 255).astype(np.uint8)), plain=True)

# 4. Weathered bleached driftwood / pine wood
rng_w = np.random.RandomState(203)
wd = np.zeros((128, 128, 3), dtype=float)
wd[:, :] = (168, 140, 106)
for y in range(128):
    wd[y, :] += math.sin(y * 0.35) * 6 + rng_w.uniform(-4, 4)
wd += rng_w.normal(0, 4.0, (128, 128, 1))
WOOD_T = p.texture('ch_wood', Image.fromarray(np.clip(wd, 0, 255).astype(np.uint8)), plain=True)

# 5. Matte painted plaster / trim helper texture
pt_arr = np.clip(np.random.RandomState(204).normal(238, 3, (64, 64, 1)).repeat(3, 2), 0, 255).astype(np.uint8)
PAINT_T = p.texture('ch_paint', Image.fromarray(pt_arr), plain=True)

# 6. Striped coastal woven cotton rug (muted seafoam, sand, cream, navy accents — unmistakably a rug, NOT dirt!)
rug = Image.new('RGB', (256, 256), (222, 210, 188))
dr = ImageDraw.Draw(rug)
stripes = [
    (0, 18, (64, 114, 130)), (18, 28, (236, 228, 210)), (28, 42, (118, 166, 164)),
    (42, 50, (206, 130, 104)), (50, 72, (228, 218, 198)), (72, 184, (92, 142, 152)),
    (184, 206, (228, 218, 198)), (206, 214, (206, 130, 104)), (214, 228, (118, 166, 164)),
    (228, 238, (236, 228, 210)), (238, 256, (64, 114, 130)),
]
for y0, y1, col in stripes:
    dr.rectangle((0, y0, 255, y1), fill=col)
# subtle woven crosshatch texture
r_arr = np.asarray(rug, float)
for x in range(0, 256, 3):
    r_arr[:, x, :] += (5 if (x // 3) % 2 else -5)
for y in range(0, 256, 4):
    r_arr[y, :, :] -= 6
r_arr += np.random.RandomState(205).normal(0, 4, (256, 256, 1))
RUG_T = p.texture('ch_rug', Image.fromarray(np.clip(r_arr, 0, 255).astype(np.uint8)), plain=True)

# 7. Opaque workshop foam-dust floor patch (matches sea-blue planks seamlessly + powdery white foam dust & shavings!)
fd_arr = fl.copy()
yy, xx = np.mgrid[0:256, 0:256]
dist = np.sqrt(((xx - 128) / 106.0) ** 2 + ((yy - 128) / 114.0) ** 2)
d_rng = np.random.RandomState(206)
noise_d = d_rng.uniform(0.75, 1.15, (256, 256))
dust_amt = np.clip((1.0 - dist) * 0.85 * noise_d, 0, 0.56)
dust_col = np.array([242.0, 240.0, 232.0])
fd_arr = fd_arr * (1.0 - dust_amt[..., None]) + dust_col * dust_amt[..., None]
fd_img = Image.fromarray(np.clip(fd_arr, 0, 255).astype(np.uint8))
dd = ImageDraw.Draw(fd_img)
for _ in range(110):
    cx = d_rng.randint(36, 220)
    cy = d_rng.randint(28, 228)
    if math.hypot((cx - 128) / 96.0, (cy - 128) / 104.0) < 0.95:
        w = d_rng.randint(2, 5)
        h = d_rng.randint(1, 3)
        dd.ellipse((cx - w, cy - h, cx + w, cy + h), fill=(248, 246, 240))
DUST_T = p.texture('ch_foamdust', fd_img, plain=True)

# 8. Surfboard graphic textures (hand-shaped classic retro stripes + basswood stringer)
def make_board_tex(name, base, stripe1, stripe2):
    im = Image.new('RGB', (128, 256), base)
    db = ImageDraw.Draw(im)
    db.rectangle((0, 72, 127, 102), fill=stripe1)
    db.rectangle((0, 106, 127, 118), fill=stripe2)
    # center basswood stringer
    db.rectangle((62, 0, 65, 255), fill=(162, 120, 74))
    arr = np.asarray(im, float) + np.random.RandomState(hash(name) % 999).normal(0, 3, (256, 128, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)

BOARD1_T = make_board_tex('ch_brd1', (240, 232, 210), (76, 158, 160), (206, 108, 80))   # cream/seafoam/coral
BOARD2_T = make_board_tex('ch_brd2', (234, 194, 96), (198, 92, 68), (244, 236, 216))    # mustard/coral/cream
BOARD3_T = make_board_tex('ch_brd3', (104, 162, 178), (242, 234, 214), (48, 88, 112))   # ocean blue/cream/navy
BOARD4_T = make_board_tex('ch_brd4', (224, 122, 98), (242, 234, 210), (88, 138, 136))   # faded coral/cream/teal
BLANK_T = p.texture('ch_blank', Image.fromarray(
    np.clip(np.random.RandomState(209).normal(244, 3, (64, 64, 1)).repeat(3, 2), 0, 255).astype(np.uint8)), plain=True)

# 9. Ribbed cream rice-paper lamp texture
lp = Image.new('RGB', (128, 128), (250, 240, 214))
dl = ImageDraw.Draw(lp)
for ry in range(8, 128, 14):
    dl.line((0, ry, 127, ry), fill=(214, 196, 162), width=2)
PAPER_T = p.texture('ch_paper', lp, plain=True)

# 10. Striped beach towel texture
tw = Image.new('RGB', (128, 128), (236, 228, 210))
dt = ImageDraw.Draw(tw)
for x in range(0, 128, 24):
    dt.rectangle((x, 0, x + 11, 127), fill=(86, 142, 158))
TOWEL_T = p.texture('ch_towel', tw, plain=True)

# 11. Chalkboard tide & workshop note (one small grounded joke!)
chalk = Image.new('RGB', (512, 256), (34, 42, 40))
dc = ImageDraw.Draw(chalk)
dc.rectangle((8, 8, 503, 247), outline=(146, 118, 84), width=8)
dc.text((256, 44), 'SHAPING BAY  -  TIDE BOARD', font=font(26, 'arialbd'), fill=(238, 226, 178), anchor='mm')
dc.line((42, 68, 470, 68), fill=(198, 212, 204), width=2)
dc.text((256, 104), 'HIGH TIDE: 4:15 PM   |   SWELL: 4-5 FT WSW', font=font(18, 'arialbd'), fill=(238, 238, 230), anchor='mm')
dc.text((256, 144), 'RULE #1: MEASURE TWICE, GLASS ONCE.', font=font(18, 'arialbd'), fill=(152, 206, 204), anchor='mm')
dc.text((256, 184), 'DOGS, WAX & SAND STAY OUTSIDE.', font=font(17, 'arialbd'), fill=(232, 158, 130), anchor='mm')
dc.text((256, 216), '(YES, EVEN YOU, DAVE.)', font=font(15, 'arialbd'), fill=(228, 224, 210), anchor='mm')
CHALK_T = p.texture('ch_chalk', chalk)

# 12. Surfboard rocker/outline blueprint poster on back workshop wall
bp = Image.new('RGB', (512, 256), (48, 84, 114))
dbp = ImageDraw.Draw(bp)
dbp.rectangle((8, 8, 503, 247), outline=(218, 232, 240), width=3)
for gx in range(32, 496, 32):
    dbp.line((gx, 16, gx, 240), fill=(64, 104, 136), width=1)
for gy in range(32, 240, 32):
    dbp.line((16, gy, 496, gy), fill=(64, 104, 136), width=1)
dbp.text((256, 34), "7'2\" EGG  -  OUTLINE & ROCKER", font=font(20, 'arialbd'), fill=(234, 242, 246), anchor='mm')
# surfboard outline curve
dbp.ellipse((58, 66, 454, 146), outline=(238, 246, 250), width=4)
dbp.line((58, 106, 454, 106), fill=(238, 246, 250), width=2)
# rocker profile below
pts = [(62 + i * 24, 198 - int(22 * ((i - 8) / 8.0) ** 2)) for i in range(17)]
dbp.line(pts, fill=(242, 214, 138), width=4)
dbp.text((256, 224), 'NOSE 4.25"   |   WIDE 21.5"   |   TAIL 14.75"', font=font(15, 'arialbd'), fill=(224, 236, 242), anchor='mm')
BLUEPRINT_T = p.texture('ch_blueprint', bp)

# 13. Doormat (woven coir)
mat = Image.new('RGB', (128, 64), (168, 136, 94))
dm = ImageDraw.Draw(mat)
for i in range(4, 64, 8):
    dm.line((0, i, 127, i), fill=(134, 104, 68), width=2)
dm.rectangle((6, 6, 121, 57), outline=(72, 114, 128), width=3)
MAT_T = p.texture('ch_mat', mat, plain=True)

# 14. Faded 1980s/92 beach photographs from REAL game camera views!
def fade_photo(img, ocean_y=None):
    """Give a real game screenshot a warm sun-bleached coastal photograph look (no harsh digital edges)."""
    w, h = img.size
    if ocean_y is not None:
        # Fill ocean horizon below pier/beach where the kit renderer skips the water surface
        d = ImageDraw.Draw(img)
        arr = np.asarray(img, float)
        mask = (np.arange(h)[:, None] > ocean_y) & (arr[..., 2] > arr[..., 0] + 35) & (arr[..., 1] > arr[..., 0] + 15)
        arr[mask] = (68, 126, 148)
        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    img = ImageEnhance.Color(img).enhance(0.62)
    img = ImageEnhance.Contrast(img).enhance(0.78)
    arr = np.asarray(img, float)
    # Sun-faded lifted shadows + warm cream highlights
    arr = arr * 0.80 + np.array([38, 34, 28])
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return img

PHOTO1 = fade_photo(pictures.photo((350, -1870, 9.5), (385, -2060, 4.0), (512, 320), fov=70))
PHOTO2 = fade_photo(pictures.photo((640, -1820, 12.0), (500, -1960, 4.0), (512, 320), fov=70), ocean_y=120)
PHOTO3 = fade_photo(pictures.photo((280, -1950, 8.0), (420, -2020, 5.0), (512, 320), fov=70), ocean_y=132)
PHOTO4 = fade_photo(pictures.photo((390, -1840, 11.0), (310, -2010, 4.0), (512, 320), fov=68), ocean_y=135)

# 15. Faded seafoam/cream linen curtain texture
curt = Image.new('RGB', (64, 128), (236, 232, 220))
dcu = ImageDraw.Draw(curt)
for x in range(0, 64, 8):
    dcu.rectangle((x, 0, x + 3, 127), fill=(214, 212, 202))
CURT_T = p.texture('ch_curtain', curt, plain=True)

# 16. Exterior small wooden house/shaper plaque beside front door (crisp 512x256)
plaque = Image.new('RGB', (512, 256), (64, 108, 126))
dpq = ImageDraw.Draw(plaque)
dpq.rectangle((10, 10, 501, 245), outline=CREAM, width=8)
dpq.text((256, 94), 'CANAL HOUSE', font=font(50, 'georgiab'), fill=CREAM, anchor='mm')
dpq.text((256, 174), 'BOARDS & REPAIRS', font=font(34, 'arialbd'), fill=(238, 214, 148), anchor='mm')
PLAQUE_T = p.texture('ch_plaque', plaque)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'shell', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=(), z0=F, z1=H):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z0
        for g0, g1 in gaps + [(z1, z1)]:
            hi = min(g0, z1)
            if hi - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, hi), pt(u0, hi)], normal, WHITEWASH_T, (252, 250, 244), 1.45)
            z = max(z, g1)
    # Sea-blue painted skirting board (0.10 m) & whitewashed timber crown trim (0.07 m)
    for b0, b1, col, thick in ((z0, z0 + 0.10, TRIM_BLUE, 0.02), (z1 - 0.07, z1, WHITEWASH, 0.022)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (b0 + b1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, b0), (v1, u1, b1)) if axis == 0 else ((u0, v0, b0), (u1, v1, b1))
                m.box(low, high, PAINT_T, col)


def solid_wall(axis, at, a0, a1, out, holes=(), thick=0.09, z0=F, z1=H):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z0
        for g0, g1 in gaps + [(z1, z1)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + thick * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Sea-blue painted plank floor covering exact L-shaped ground footprint (no overlap with outside)
flat(X_WIN, Y_WIN, X_RETURN, Y_ALCOVE, F, True, FLOOR_T, 1.35)          # corner window bay
flat(X_NW, Y_ALCOVE, X_RETURN, Y_BACK, F, True, FLOOR_T, 1.35)          # NW alcove + back living
flat(X_RETURN, Y_FRONT, X_EAST, Y_BACK, F, True, FLOOR_T, 1.35)         # main front-to-back east + center
flat(-0.90, Y_DOOR, 1.84, Y_FRONT, F, True, FLOOR_T, 1.35)              # front door recess bay
flat(DOOR_RAW[0], -3.05, DOOR_RAW[1], Y_DOOR, F, True, FLOOR_T, 1.35)   # door threshold to outer face

# Whitewashed board ceiling (extended tightly to outer wall planes over corner window recess!)
flat(CWIN_X0 - 0.04, CWIN_Y0 - 0.04, X_RETURN + 0.02, Y_ALCOVE + 0.04, H, False, CEIL_T, 1.4, light=1.12)
flat(X_NW - 0.04, Y_ALCOVE - 0.02, X_RETURN + 0.02, Y_BACK + 0.04, H, False, CEIL_T, 1.4, light=1.12)
flat(X_RETURN - 0.02, Y_FRONT - 0.04, X_EAST + 0.04, Y_BACK + 0.04, H, False, CEIL_T, 1.4, light=1.12)
flat(-0.92, Y_DOOR - 0.04, 1.86, Y_FRONT + 0.02, H, False, CEIL_T, 1.4, light=1.12)
# Thick double-sided ceiling & corner-window header soffit boxes (zero sky slits above the glass!)
m.box((CWIN_X0 - 0.06, CWIN_Y0 - 0.06, CWIN_HEAD - 0.02), (X_RETURN + 0.04, Y_WIN + 0.02, H + 0.06), WHITEWASH_T, WHITEWASH, solid=True)
m.box((CWIN_X0 - 0.06, CWIN_Y0 - 0.06, CWIN_HEAD - 0.02), (X_WIN + 0.02, Y_ALCOVE + 0.04, H + 0.06), WHITEWASH_T, WHITEWASH, solid=True)
# Solid wall return jambs sealing corner window outer edges tightly to interior walls (kills all 1-sided/gap/slit errors!)
m.box((CWIN_X1 - 0.02, Y_FRONT - 0.04, F - 0.04), (X_RETURN + 0.02, Y_WIN + 0.02, H + 0.04), WHITEWASH_T, WHITEWASH, solid=True)
m.box((X_NW - 0.04, CWIN_Y1 - 0.02, F - 0.04), (X_WIN + 0.02, Y_ALCOVE + 0.02, H + 0.04), WHITEWASH_T, WHITEWASH, solid=True)

# Exposed whitewashed/bleached-pine ceiling beams running N-S (gives rich ceiling texture & anchors lamps/boards)
for bx in (-5.35, -3.55, -1.75, 0.15, 1.75):
    by0 = Y_WIN if bx < X_RETURN else Y_FRONT
    m.box((bx - 0.06, by0, H - 0.12), (bx + 0.06, Y_BACK, H), WOOD_T, (226, 214, 194))

# Floor collision slab (thick downward so nothing falls through)
m.solid((X_NW - 0.10, Y_DOOR - 0.12, F - 0.25), (X_EAST + 0.10, Y_BACK + 0.10, F))

# Outer interior walls with exact window and door holes
back_holes = [(BWIN_X0, BWIN_X1, BWIN_SILL, BWIN_HEAD)]
cwin_front_holes = [(CWIN_X0, CWIN_X1, CWIN_SILL, CWIN_HEAD)]
cwin_side_holes = [(CWIN_Y0, CWIN_Y1, CWIN_SILL, CWIN_HEAD)]
door_holes = [(DOOR_X0, DOOR_X1, F, DOOR_HEAD)]

wall(1, Y_BACK, X_NW, X_EAST, -1, back_holes)
wall(0, X_EAST, Y_FRONT, Y_BACK, -1)
wall(0, X_NW, Y_ALCOVE, Y_BACK, 1)
wall(1, Y_ALCOVE, X_NW, X_WIN, 1)
wall(0, X_WIN, Y_WIN, Y_ALCOVE, 1, cwin_side_holes)
wall(1, Y_WIN, X_WIN, X_RETURN, 1, cwin_front_holes)
wall(0, X_RETURN, Y_FRONT, Y_WIN, -1)
wall(1, Y_FRONT, X_RETURN, -0.90, 1)
wall(1, Y_FRONT, 1.84, X_EAST, 1)
wall(0, -0.90, Y_DOOR, Y_FRONT, 1)
wall(0, 1.84, Y_DOOR, Y_FRONT, -1)
wall(1, Y_DOOR, -0.90, 1.84, 1, door_holes)

# Solid outer walls
solid_wall(1, Y_BACK, X_NW, X_EAST, 1, back_holes)
solid_wall(0, X_EAST, Y_FRONT, Y_BACK, 1)
solid_wall(0, X_NW, Y_ALCOVE, Y_BACK, -1)
solid_wall(1, Y_ALCOVE, X_NW, X_WIN, -1)
solid_wall(0, X_WIN, Y_WIN, Y_ALCOVE, -1, cwin_side_holes)
solid_wall(1, Y_WIN, X_WIN, X_RETURN, -1, cwin_front_holes)
solid_wall(0, X_RETURN, Y_FRONT, Y_WIN, 1)
solid_wall(1, Y_FRONT, X_RETURN, -0.90, -1)
solid_wall(1, Y_FRONT, 1.84, X_EAST, -1)
solid_wall(0, -0.90, Y_DOOR, Y_FRONT, -1)
solid_wall(0, 1.84, Y_DOOR, Y_FRONT, 1)
solid_wall(1, Y_DOOR, -0.90, 1.84, -1, door_holes)

# Interior partition walls (double-sided whitewashed boards, 0.12 m thick, framed open doorways)
live_hole = [(LIVE_DOOR[0], LIVE_DOOR[1], F, LIVE_DOOR[2])]
shop_hole = [(SHOP_DOOR[0], SHOP_DOOR[1], F, SHOP_DOOR[2])]
wall(0, PX_W, Y_FRONT, Y_BACK, -1, live_hole)
wall(0, PX_E, Y_FRONT, Y_BACK, 1, live_hole)
solid_wall(0, PX_W, Y_FRONT, Y_BACK, 1, live_hole, thick=0.12)

wall(1, PY_S, PX_E, X_EAST, -1, shop_hole)
wall(1, PY_N, PX_E, X_EAST, 1, shop_hole)
solid_wall(1, PY_S, PX_E, X_EAST, 1, shop_hole, thick=0.12)

# Clean wood casings framing both interior open doorways
for d0, d1, dh in (LIVE_DOOR,):
    m.box((PX_W - 0.015, d0 - 0.04, F), (PX_E + 0.015, d0, dh + 0.04), WOOD_T, (218, 200, 174))
    m.box((PX_W - 0.015, d1, F), (PX_E + 0.015, d1 + 0.04, dh + 0.04), WOOD_T, (218, 200, 174))
    m.box((PX_W - 0.015, d0 - 0.04, dh), (PX_E + 0.015, d1 + 0.04, dh + 0.05), WOOD_T, (218, 200, 174))
for d0, d1, dh in (SHOP_DOOR,):
    m.box((d0 - 0.04, PY_S - 0.015, F), (d0, PY_N + 0.015, dh + 0.04), WOOD_T, (218, 200, 174))
    m.box((d1, PY_S - 0.015, F), (d1 + 0.04, PY_N + 0.015, dh + 0.04), WOOD_T, (218, 200, 174))
    m.box((d0 - 0.04, PY_S - 0.015, dh), (d1 + 0.04, PY_N + 0.015, dh + 0.05), WOOD_T, (218, 200, 174))

m.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)
FRAME_COL = (66, 92, 108)


def win_bar(axis, u0, u1, z0, z1, pane_at, deep=0.035, colour=FRAME_COL):
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - deep, pane_at + deep
    low[1 - axis], high[1 - axis] = u0, u1
    frames.mesh.box(low, high, PAINT_T, colour)


def build_grid_window(axis, a0, a1, z0, z1, pane_at, inner, cols=3, rows=2):
    # Outer frame
    win_bar(axis, a0, a1, z0, z0 + 0.05, pane_at)
    win_bar(axis, a0, a1, z1 - 0.05, z1, pane_at)
    win_bar(axis, a0, a0 + 0.05, z0, z1, pane_at)
    win_bar(axis, a1 - 0.05, a1, z0, z1, pane_at)
    # Mullions matching exterior grid
    for c in range(1, cols):
        u = a0 + (a1 - a0) * c / cols
        win_bar(axis, u - 0.025, u + 0.025, z0, z1, pane_at, deep=0.028)
    for r in range(1, rows):
        z = z0 + (z1 - z0) * r / rows
        win_bar(axis, a0, a1, z - 0.025, z + 0.025, pane_at, deep=0.028)
    # Clear glass pane
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    normal = (1, 0, 0) if axis == 0 else (0, -1, 0)
    glass.mesh.face([pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)],
                    normal, 'a51_glass', (214, 228, 234), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    # Bleached driftwood interior sill
    low, high = [0, 0, z0 - 0.04], [0, 0, z0 + 0.015]
    sign_in = 1 if (axis == 0 and inner > pane_at) or (axis == 1 and inner > pane_at) else -1
    low[axis], high[axis] = sorted((pane_at, inner + 0.06 * sign_in))
    low[1 - axis], high[1 - axis] = a0 - 0.04, a1 + 0.04
    frames.mesh.box(low, high, WOOD_T, (216, 198, 172))


# Front & side wrap-around corner windows
build_grid_window(1, CWIN_X0, CWIN_X1, CWIN_SILL, CWIN_HEAD, CWIN_Y0, Y_WIN, cols=3, rows=2)
build_grid_window(0, CWIN_Y0, CWIN_Y1, CWIN_SILL, CWIN_HEAD, CWIN_X0, X_WIN, cols=3, rows=2)
# Corner structural post
frames.mesh.box((CWIN_X0 - 0.04, CWIN_Y0 - 0.04, CWIN_SILL - 0.04), (CWIN_X0 + 0.08, CWIN_Y0 + 0.08, CWIN_HEAD + 0.02),
                PAINT_T, FRAME_COL, solid=True)
# Lower exterior apron below corner window sill (hides sub-floor cavity from patio view)
frames.mesh.box((CWIN_X0 - 0.04, CWIN_Y0 - 0.03, -3.52), (CWIN_X1, CWIN_Y0 + 0.14, CWIN_SILL), PAINT_T, (112, 134, 146))
frames.mesh.box((CWIN_X0 - 0.03, CWIN_Y0 - 0.04, -3.52), (CWIN_X0 + 0.14, CWIN_Y1, CWIN_SILL), PAINT_T, (112, 134, 146))

# Back garden window
build_grid_window(1, BWIN_X0, BWIN_X1, BWIN_SILL, BWIN_HEAD, 4.66, Y_BACK, cols=2, rows=2)
frames.mesh.box((BWIN_X0 - 0.02, Y_BACK + 0.02, -3.30), (BWIN_X1 + 0.02, 4.70, BWIN_SILL), PAINT_T, (176, 168, 152))

# Front door jamb panels bridging painted doorkb_1_256 (1.469 m) to shop_narrow (0.95 m)
frames.mesh.box((DOOR_RAW[0] - 0.02, -3.04, F - 0.06), (DOOR_X0 + 0.03, Y_DOOR + 0.01, DOOR_HEAD + 0.04), PAINT_T, FRAME_COL, solid=True)
frames.mesh.box((DOOR_X1 - 0.03, -3.04, F - 0.06), (DOOR_RAW[1] + 0.02, Y_DOOR + 0.01, DOOR_HEAD + 0.04), PAINT_T, FRAME_COL, solid=True)
frames.mesh.box((DOOR_RAW[0] - 0.02, -3.04, DOOR_HEAD - 0.03), (DOOR_RAW[1] + 0.02, Y_DOOR + 0.01, DOOR_HEAD + 0.08), PAINT_T, FRAME_COL, solid=True)
# Extra back-window solid whitewashed reveal jambs (bridges outer y=4.695 to inner y=4.56)
frames.mesh.box((BWIN_X0 - 0.04, Y_BACK - 0.01, F - 0.02), (BWIN_X0 + 0.02, 4.705, BWIN_HEAD + 0.03), WHITEWASH_T, WHITEWASH)
frames.mesh.box((BWIN_X1 - 0.02, Y_BACK - 0.01, F - 0.02), (BWIN_X1 + 0.04, 4.705, BWIN_HEAD + 0.03), WHITEWASH_T, WHITEWASH)
frames.mesh.box((BWIN_X0 - 0.04, Y_BACK - 0.01, BWIN_HEAD - 0.01), (BWIN_X1 + 0.04, 4.705, BWIN_HEAD + 0.05), WHITEWASH_T, WHITEWASH)
# Solid corner-window lower return caps closing outer sill band cleanly
frames.mesh.box((CWIN_X0 - 0.05, CWIN_Y0 - 0.05, F - 0.05), (X_RETURN + 0.02, Y_WIN + 0.01, CWIN_SILL + 0.02), PAINT_T, FRAME_COL, solid=True)
frames.mesh.box((CWIN_X0 - 0.05, CWIN_Y0 - 0.05, F - 0.05), (X_WIN + 0.01, Y_ALCOVE + 0.02, CWIN_SILL + 0.02), PAINT_T, FRAME_COL, solid=True)

# Wooden curtain rod & soft open cream linen curtains flanking the back window (never cross the glass!)
frames.mesh.rod((BWIN_X0 - 0.36, Y_BACK - 0.08, BWIN_HEAD + 0.11), (BWIN_X1 + 0.36, Y_BACK - 0.08, BWIN_HEAD + 0.11),
                0.018, WOOD_T, (152, 126, 94), sides=8)
for cx0, cx1 in ((BWIN_X0 - 0.34, BWIN_X0 - 0.04), (BWIN_X1 + 0.04, BWIN_X1 + 0.34)):
    frames.mesh.box((cx0, Y_BACK - 0.11, F + 0.18), (cx1, Y_BACK - 0.05, BWIN_HEAD + 0.10), CURT_T, (242, 238, 226))

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging clear glass front door (fits painted silver-framed door in close_door.png!)
front_door = p.door('shop_narrow', (DOOR_X0, -2.97, F), 0)

# Exterior house sign plaque mounted on front wall right next to the glass-block door bay
_pw, _ph, _pd = 0.72, 0.36, 0.025
_pv = np.array([
    [-_pw / 2, -_pd, 1.50], [_pw / 2, -_pd, 1.50], [_pw / 2, -_pd, 1.50 + _ph], [-_pw / 2, -_pd, 1.50 + _ph],
    [-_pw / 2, 0.005, 1.50], [_pw / 2, 0.005, 1.50], [_pw / 2, 0.005, 1.50 + _ph], [-_pw / 2, 0.005, 1.50 + _ph],
], float)
_pt = np.array([[0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_pmat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_puv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_pn = np.array([[0, -1, 0]] * 4 + [[0, 1, 0]] * 4, float)
_pday = np.full((8, 4), 255, np.uint8)
_pmats = [dff.material(PLAQUE_T, (255, 255, 255, 255), (1.0, 0.0, 1.0)),
          dff.material(PAINT_T, (*FRAME_COL, 255), (1.0, 0.0, 1.0))]
p.wall_sign([dff.Part(_pv, _pt, _pmat, _pmats, _puv, _pn, _pday, _pday)], (-1.62, -2.76, F))

# ---------------------------------------------------------------------------------------------------- cut vencanhou01_lax
ROOM_BOXES = [
    ((X_WIN - 0.03, Y_WIN - 0.03, F - 0.06), (X_RETURN + 0.03, Y_ALCOVE + 0.03, H + 0.04)),
    ((X_NW - 0.03, Y_ALCOVE - 0.03, F - 0.06), (X_RETURN + 0.03, Y_BACK + 0.03, H + 0.04)),
    ((X_RETURN - 0.03, Y_FRONT - 0.03, F - 0.06), (X_EAST + 0.03, Y_BACK + 0.03, H + 0.04)),
    ((-0.92, Y_DOOR - 0.03, F - 0.06), (1.86, Y_FRONT + 0.03, H + 0.04)),
]
VIS_HOLES = [
    ((DOOR_RAW[0], -3.08, -3.35), (DOOR_RAW[1], Y_DOOR + 0.04, DOOR_HEAD + 0.04)),
    ((CWIN_X0 - 0.03, CWIN_Y0 - 0.06, -3.52), (CWIN_X1 + 0.02, Y_WIN + 0.04, CWIN_HEAD + 0.01)),
    ((CWIN_X0 - 0.06, CWIN_Y0 - 0.03, -3.52), (X_WIN + 0.04, CWIN_Y1 + 0.02, CWIN_HEAD + 0.01)),
    ((BWIN_X0 - 0.01, Y_BACK - 0.04, -3.30), (BWIN_X1 + 0.01, 4.74, BWIN_HEAD + 0.01)),
]
COL_HOLES = [
    ((DOOR_RAW[0], -3.15, -3.35), (DOOR_RAW[1], Y_DOOR + 0.06, DOOR_HEAD + 0.04)),
    ((CWIN_X0 - 0.06, CWIN_Y0 - 0.12, F + 0.02), (CWIN_X1, Y_WIN + 0.06, CWIN_HEAD)),
    ((CWIN_X0 - 0.12, CWIN_Y0 - 0.06, F + 0.02), (X_WIN + 0.06, CWIN_Y1, CWIN_HEAD)),
    ((BWIN_X0, Y_BACK - 0.06, BWIN_SILL), (BWIN_X1, 4.92, BWIN_HEAD)),
]

parts = []
for q in B.parts:
    for lo, hi in ROOM_BOXES:
        q = cut.part(q, lo, hi, **p.in_building(B))
    for lo, hi in VIS_HOLES:
        q = cut.part(q, lo, hi, **p.in_building(B))
    parts.append(q)

solid = B.collision
for lo, hi in ROOM_BOXES:
    solid = cut.collision(solid, lo, hi, **p.in_building(B))
for lo, hi in COL_HOLES:
    solid = cut.collision(solid, lo, hi, **p.in_building(B))

# vencanhou01_lax appears 6 times on the map -> swap ONLY this instance using its own model number!
old_b = B
old_num = B.number
new_b = scene.Thing(B.name, B.archive, B.position, B.rows, parts, solid, B.number, B.quaternion)
p.model(new_b, 'ar_canalh_bldg')
p.context[p.context.index(old_b)] = new_b
p.building = new_b
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (old_num, new_b.number, *old_b.position))
B = new_b

# Frosted decorative mid-century glass-block masonry framing the entry door & stairwell
p.explain('glassblock_law is still painted glass',
          'the glassblock_law panels are frosted architectural glass-block masonry framing the recessed entry bay and upper stairwell wall, not see-through windows')

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0):
    s = sets.Set(p, 'prop %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def surfboard_mesh(mesh, cx, cy, cz, length=2.20, width=0.52, tex=BOARD1_T, axis='y', tilt_x=0.0, fins=1, stringer=True):
    """Add a smooth contoured surfboard (nose, wide midpoint, tapered squash tail, thickness taper & fin(s))."""
    segs = 10
    thick = 0.052
    pts = []
    for i in range(segs + 1):
        t = i / segs  # 0=tail, 1=nose
        u = (t - 0.5) * length
        # realistic surfboard outline width profile (nose narrower, tail medium squash)
        w = width * math.sin(math.pi * (t ** 0.78)) * 0.5
        if t < 0.08:
            w = max(w, width * 0.22)
        if t > 0.96:
            w = max(w, 0.03)
        # rocker curve (slight lift at nose & tail)
        rock = 0.065 * ((t - 0.45) * 2.0) ** 2
        if axis == 'y':
            pts.append((u, w, rock))
        else:
            pts.append((u, w, rock))
    # Build top & bottom deck strips + edge rail
    for i in range(segs):
        u0, w0, r0 = pts[i]
        u1, w1, r1 = pts[i + 1]
        v0, v1 = i / segs, (i + 1) / segs
        if axis == 'y':
            t_quad = [(cx - w0, cy + u0, cz + r0 + thick), (cx + w0, cy + u0, cz + r0 + thick),
                      (cx + w1, cy + u1, cz + r1 + thick), (cx - w1, cy + u1, cz + r1 + thick)]
            b_quad = [(cx - w1, cy + u1, cz + r1), (cx + w1, cy + u1, cz + r1),
                      (cx + w0, cy + u0, cz + r0), (cx - w0, cy + u0, cz + r0)]
            l_quad = [(cx - w0, cy + u0, cz + r0), (cx - w1, cy + u1, cz + r1),
                      (cx - w1, cy + u1, cz + r1 + thick), (cx - w0, cy + u0, cz + r0 + thick)]
            r_quad = [(cx + w1, cy + u1, cz + r1), (cx + w0, cy + u0, cz + r0),
                      (cx + w0, cy + u0, cz + r0 + thick), (cx + w1, cy + u1, cz + r1 + thick)]
            mesh.face(t_quad, (0, 0, 1), tex, (255, 255, 255), uv=[(0, v0), (1, v0), (1, v1), (0, v1)])
            mesh.face(b_quad, (0, 0, -1), tex, (242, 240, 236), uv=[(0, v1), (1, v1), (1, v0), (0, v0)])
            mesh.face(l_quad, (-1, 0, 0), tex, (226, 224, 218), uv=[(0, v0), (0, v1), (0.08, v1), (0.08, v0)])
            mesh.face(r_quad, (1, 0, 0), tex, (226, 224, 218), uv=[(1, v1), (1, v0), (0.92, v0), (0.92, v1)])
    # Sleek tapered swept-back surfboard fin(s) underneath near tail
    fin_offsets = [0.0] if fins == 1 else [-width * 0.25, width * 0.25] if fins == 2 else [-width * 0.26, 0.0, width * 0.26]
    ty = cy - length * 0.34
    for fx in fin_offsets:
        x0, x1 = cx + fx - 0.006, cx + fx + 0.006
        f_col = (54, 72, 82)
        q_l = [(x0, ty + 0.06, cz + 0.01), (x0, ty - 0.06, cz + 0.01),
               (x0, ty - 0.11, cz - 0.10), (x0, ty - 0.02, cz - 0.10)]
        q_r = [(x1, ty - 0.06, cz + 0.01), (x1, ty + 0.06, cz + 0.01),
               (x1, ty - 0.02, cz - 0.10), (x1, ty - 0.11, cz - 0.10)]
        mesh.face(q_l, (-1, 0, 0), PAINT_T, f_col)
        mesh.face(q_r, (1, 0, 0), PAINT_T, f_col)


def hang_board(name, cx, cy, z, length, width, tex, fins=1):
    """Suspend a surfboard horizontally under the ceiling on braided rope slings."""
    s = sets.Set(p, name, (0, 0, 0), 270, 0)
    surfboard_mesh(s.mesh, cx, cy, z, length=length, width=width, tex=tex, fins=fins)
    for dy in (-length * 0.28, length * 0.28):
        ry = cy + dy
        s.mesh.rod((cx - width * 0.56, ry, H - 0.01), (cx - width * 0.52, ry, z - 0.01), 0.010, WOOD_T, (186, 166, 134), sides=6)
        s.mesh.rod((cx + width * 0.56, ry, H - 0.01), (cx + width * 0.52, ry, z - 0.01), 0.010, WOOD_T, (186, 166, 134), sides=6)
        s.mesh.box((cx - width * 0.56, ry - 0.02, z - 0.025), (cx + width * 0.56, ry + 0.02, z), WOOD_T, (172, 146, 114))
    s.mesh.make()


def paper_lamp(name, x, y, drop=0.56, radius=0.22):
    """Warm ribbed round rice-paper globe lantern hanging on a thin dark braided cord."""
    s = sets.Set(p, name, (x, y, H), 270, 0)
    sm = s.mesh
    sm.rod((0, 0, 0.0), (0, 0, -drop + radius), 0.008, PAINT_T, (52, 48, 44), sides=6)
    sm.rod((0, 0, -0.02), (0, 0, 0.0), 0.055, PAINT_T, (226, 222, 212), sides=10)
    # Build faceted lantern globe (3 stacked octagonal rings -> smooth glowing paper ball!)
    cz = -drop
    rings = [(-radius * 0.96, radius * 0.34), (-radius * 0.52, radius * 0.86), (0.0, radius),
             (radius * 0.52, radius * 0.86), (radius * 0.96, radius * 0.34)]
    sides = 10
    for (z0, r0), (z1, r1) in zip(rings, rings[1:]):
        for i in range(sides):
            a0 = 2 * math.pi * i / sides
            a1 = 2 * math.pi * (i + 1) / sides
            p0 = (r0 * math.cos(a0), r0 * math.sin(a0), cz + z0)
            p1 = (r0 * math.cos(a1), r0 * math.sin(a1), cz + z0)
            p2 = (r1 * math.cos(a1), r1 * math.sin(a1), cz + z1)
            p3 = (r1 * math.cos(a0), r1 * math.sin(a0), cz + z1)
            nx = math.cos((a0 + a1) / 2)
            ny = math.sin((a0 + a1) / 2)
            sm.face([p0, p1, p2, p3], (nx, ny, 0.1), PAPER_T, (255, 244, 218),
                    uv=[(i / sides, 0), ((i + 1) / sides, 0), ((i + 1) / sides, 1), (i / sides, 1)], light=1.45)
    # Bottom & top bamboo ring rims
    sm.rod((0, 0, cz - radius * 0.98), (0, 0, cz - radius * 0.92), radius * 0.35, WOOD_T, (132, 102, 72), sides=10)
    sm.rod((0, 0, cz + radius * 0.92), (0, 0, cz + radius * 0.98), radius * 0.35, WOOD_T, (132, 102, 72), sides=10)
    sm.make()


def shell_cluster(mesh, cx, cy, cz, scale=1.0):
    """Add a small cluster of sculpted spiral conch, scalloped shells & a starfish."""
    # Cream spiral conch
    mesh.rod((cx, cy, cz + 0.03 * scale), (cx + 0.10 * scale, cy + 0.04 * scale, cz + 0.045 * scale),
             0.042 * scale, PAINT_T, (242, 224, 198), end_radius=0.014 * scale, sides=8)
    # Pinkish scallop fan
    mesh.box((cx - 0.08 * scale, cy - 0.06 * scale, cz), (cx - 0.01 * scale, cy + 0.02 * scale, cz + 0.022 * scale),
             PAINT_T, (226, 178, 162))
    # Pale sandy scallop
    mesh.box((cx + 0.03 * scale, cy - 0.09 * scale, cz), (cx + 0.10 * scale, cy - 0.02 * scale, cz + 0.02 * scale),
             PAINT_T, (236, 226, 206))
    # Coral starfish (crossed bars)
    for ang in (0, 72, 144, 216, 288):
        a = math.radians(ang)
        mesh.rod((cx - 0.03 * scale, cy + 0.07 * scale, cz + 0.01 * scale),
                 (cx - 0.03 * scale + 0.055 * scale * math.cos(a), cy + 0.07 * scale + 0.055 * scale * math.sin(a), cz + 0.008 * scale),
                 0.012 * scale, PAINT_T, (216, 128, 102), end_radius=0.004 * scale, sides=6)


# ---------------------------------------------------------------------------------------------------- LIVING SUNROOM (WEST)
# 1. Rope hammock slung diagonally across the sunlit NW corner window bay (anchored cleanly inside beams!)
ham = sets.Set(p, 'hammock', (-4.72, -0.35, F), 270, 10)
hm = ham.mesh
# Hammock axis rotated 42° diagonally in NW corner window bay
ang_h = math.radians(42)
hx_d, hy_d = math.cos(ang_h), math.sin(ang_h)
px_d, py_d = -hy_d, hx_d


def hpt(u, v, z):
    return (u * hx_d + v * px_d, u * hy_d + v * py_d, z)


# Hanging ropes from ceiling beams up high (z=H-F=2.62) down to wooden spreader bars
for side in (-1, 1):
    bar_u = side * 0.88
    anchor = hpt(side * 1.18, 0.0, H - F - 0.02)
    bar_l = hpt(bar_u, -0.34, 0.98)
    bar_r = hpt(bar_u, 0.34, 0.98)
    hm.rod(anchor, hpt(side * 1.06, 0.0, 1.44), 0.013, WOOD_T, (206, 186, 152), sides=6)
    for bv in (-0.28, -0.09, 0.09, 0.28):
        hm.rod(hpt(side * 1.06, 0.0, 1.44), hpt(bar_u, bv, 0.98), 0.008, WOOD_T, (214, 196, 162), sides=6)
    hm.rod(bar_l, bar_r, 0.024, WOOD_T, (158, 122, 82), sides=8)
# Curved sagged cream canvas sling (6 segments across length, closed box thickness so never 1-sided!)
sag_u = [-0.88, -0.58, -0.24, 0.24, 0.58, 0.88]
sag_z = [0.98, 0.72, 0.56, 0.56, 0.72, 0.98]
thk = 0.032
for (u0, z0), (u1, z1) in zip(zip(sag_u, sag_z), zip(sag_u[1:], sag_z[1:])):
    p00, p01 = hpt(u0, -0.34, z0), hpt(u0, 0.34, z0)
    p11, p10 = hpt(u1, 0.34, z1), hpt(u1, -0.34, z1)
    b00, b01 = hpt(u0, -0.34, z0 - thk), hpt(u0, 0.34, z0 - thk)
    b11, b10 = hpt(u1, 0.34, z1 - thk), hpt(u1, -0.34, z1 - thk)
    hm.face([p00, p10, p11, p01], (0, 0, 1), CURT_T, (242, 232, 208), fit=True)
    hm.face([b01, b11, b10, b00], (0, 0, -1), CURT_T, (226, 214, 188), fit=True)
    hm.face([p00, b00, b10, p10], (-px_d, -py_d, 0), CURT_T, (232, 222, 198), fit=True)
    hm.face([p11, b11, b01, p01], (px_d, py_d, 0), CURT_T, (232, 222, 198), fit=True)
# Tucked striped pillow at head end of hammock (closed 6-sided prism aligned to hammock axis!)
def rot_box(u0, u1, v0, v1, z0, z1, tex, col):
    c000, c100 = hpt(u0, v0, z0), hpt(u1, v0, z0)
    c110, c010 = hpt(u1, v1, z0), hpt(u0, v1, z0)
    c001, c101 = hpt(u0, v0, z1), hpt(u1, v0, z1)
    c111, c011 = hpt(u1, v1, z1), hpt(u0, v1, z1)
    hm.face([c001, c101, c111, c011], (0, 0, 1), tex, col, fit=True)
    hm.face([c010, c110, c100, c000], (0, 0, -1), tex, col, fit=True)
    hm.face([c000, c100, c101, c001], (-px_d, -py_d, 0), tex, col, fit=True)
    hm.face([c110, c010, c011, c111], (px_d, py_d, 0), tex, col, fit=True)
    hm.face([c010, c000, c001, c011], (-hx_d, -hy_d, 0), tex, col, fit=True)
    hm.face([c100, c110, c111, c101], (hx_d, hy_d, 0), tex, col, fit=True)

rot_box(-0.82, -0.54, -0.22, 0.22, 0.80, 0.94, TOWEL_T, (255, 255, 255))
hm.solid((-0.85, -0.75, 0.40), (0.85, 0.75, 1.05))
ham.occupies((-0.85, -0.75, 0.0), (0.85, 0.75, 1.45))
hm.make()

# 2. Coastal woven striped rug (centered under living area — clearly a coastal rug!)
rug_s = sets.Set(p, 'coastal rug', (-2.95, 0.72, F), 270, 11)
rug_s.mesh.face([(-1.18, -0.92, 0.006), (1.18, -0.92, 0.006), (1.18, 0.92, 0.006), (-1.18, 0.92, 0.006)],
                (0, 0, 1), RUG_T, (255, 255, 255), fit=True)
rug_s.mesh.make()

# 3. Low driftwood coffee table with seashell bowl, mugs & surf magazines
ct = sets.Set(p, 'coffee table', (-2.95, 0.48, F), 270, 12)
cm = ct.mesh
cm.box((-0.58, -0.31, 0.39), (0.58, 0.31, 0.44), WOOD_T, (224, 206, 178))
for lx in (-0.50, 0.44):
    for ly in (-0.24, 0.18):
        cm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.39), WOOD_T, (176, 152, 120))
cm.box((-0.46, -0.20, 0.12), (0.46, 0.20, 0.15), WOOD_T, (194, 172, 140))
# Shallow ceramic bowl filled with seashells & starfish
cm.vessel((-0.14, 0.02, 0.44), 0.065, 0.15, 0.015, 0.04, (236, 230, 218), (222, 206, 180))
shell_cluster(cm, -0.14, 0.02, 0.47, scale=0.88)
# Two colorful vintage magazines
cm.box((0.18, -0.20, 0.44), (0.46, -0.02, 0.452), PAINT_T, (86, 146, 162))
cm.box((0.20, -0.18, 0.452), (0.48, 0.00, 0.464), PAINT_T, (218, 134, 102))
cm.solid((-0.58, -0.31, 0), (0.58, 0.31, 0.44))
ct.occupies((-0.58, -0.31, 0), (0.58, 0.31, 0.55))
cm.make()
sets.cup(p, (-2.66, 0.64, F + 0.44), 190, (242, 236, 224), mug=True, seed=13)
sets.cup(p, (-2.52, 0.52, F + 0.44), 240, (96, 148, 162), mug=True, seed=14)

# 4. Bespoke slatted-pine coastal sofa with faded seafoam cushions (front faces -y toward coffee table & corner window!)
sofa = sets.Set(p, 'coastal sofa', (-3.00, 2.28, F), 270, 15)
sm = sofa.mesh
sm.box((-0.95, -0.38, 0.14), (0.95, 0.36, 0.24), WOOD_T, (186, 162, 130))      # base frame
for lx in (-0.92, 0.84):
    sm.box((lx, -0.36, 0.0), (lx + 0.08, 0.34, 0.62), WOOD_T, (192, 168, 136))  # slatted side arms
    sm.box((lx - 0.01, -0.39, 0.62), (lx + 0.09, 0.36, 0.66), WOOD_T, (214, 192, 158))
sm.box((-0.94, 0.28, 0.24), (0.94, 0.38, 0.86), WOOD_T, (186, 162, 130))      # backrest frame
# 3 plump faded seafoam seat cushions + 3 cream/coral back cushions
for i, cx in enumerate((-0.56, 0.0, 0.56)):
    sm.box((cx - 0.27, -0.37, 0.24), (cx + 0.27, 0.26, 0.41), CURT_T, (134, 178, 176))
    bc = (238, 228, 206) if i != 1 else (218, 142, 118)
    sm.box((cx - 0.26, 0.08, 0.41), (cx + 0.26, 0.29, 0.82), CURT_T, bc)
sm.solid((-0.95, -0.38, 0), (0.95, 0.38, 0.86))
sm.solid((-0.94, 0.06, 0.24), (0.94, 0.36, 0.86))
sm.solid((-0.94, -0.36, 0.24), (0.94, 0.06, 0.44))
sofa.occupies((-0.95, -0.38, 0), (0.95, 0.38, 0.90))
sm.make()

# Classic wooden rocking chair (2096, front is -y) angled toward the coffee table & sofa
prop(2096, -4.48, 1.12, 340)

# 5. Beach kitchenette & coffee corner in NW alcove (completely clear of back window x=-3.79..-2.28!)
kit_s = sets.Set(p, 'kitchenette', (-5.88, Y_BACK, F), 270, 20)
km = kit_s.mesh
# Main whitewashed counter cabinet (width 2.04 m, x=-6.90..-4.86, y=3.96..4.56)
km.box((-1.02, -0.60, 0.0), (1.02, -0.02, 0.86), WHITEWASH_T, (242, 240, 232))
km.box((-1.02, -0.62, 0.0), (1.02, -0.59, 0.10), PAINT_T, SEA_BLUE)
for dx in (-0.64, 0.0, 0.64):
    km.box((dx - 0.28, -0.615, 0.15), (dx + 0.28, -0.595, 0.78), PAINT_T, (226, 224, 214))
    km.box((dx + 0.16, -0.635, 0.46), (dx + 0.19, -0.61, 0.62), STEEL, (196, 200, 204))
# Butcher-block pine countertop & seafoam backsplash
km.box((-1.04, -0.63, 0.86), (1.04, -0.02, 0.90), WOOD_T, (218, 190, 148))
km.box((-1.04, -0.06, 0.90), (1.04, -0.02, 1.18), PAINT_T, (132, 174, 172))
# Stainless steel sink basin & drain
km.box((-0.18, -0.52, 0.90), (0.42, -0.14, 0.912), STEEL, (108, 114, 120))
km.rod((0.12, -0.33, 0.912), (0.12, -0.33, 0.918), 0.036, STEEL, (42, 46, 50), sides=8)
# Kettle & cutting board + open shelf above
km.rod((-0.68, -0.34, 0.90), (-0.68, -0.34, 1.07), 0.09, STEEL, (206, 210, 214), end_radius=0.075, sides=10)
km.rod((-0.68, -0.34, 1.07), (-0.68, -0.34, 1.10), 0.02, PAINT_T, (44, 46, 50), sides=8)
km.box((0.52, -0.50, 0.90), (0.92, -0.20, 0.928), WOOD_T, (204, 168, 118))
km.box((-0.96, -0.28, 1.56), (0.96, -0.02, 1.60), WOOD_T, (212, 186, 146))
for bx in (-0.72, 0.72):
    km.box((bx - 0.03, -0.24, 1.44), (bx + 0.03, -0.02, 1.56), STEEL, (76, 82, 88))
# Glass jars & ceramic bowls on shelf
for jx, jh, col in ((-0.68, 0.17, (198, 142, 84)), (-0.42, 0.15, (238, 232, 218)), (-0.18, 0.18, (108, 152, 160))):
    km.rod((jx, -0.14, 1.60), (jx, -0.14, 1.60 + jh), 0.06, PAINT_T, col, sides=10)
km.vessel((0.36, -0.15, 1.60), 0.08, 0.10, 0.012, 0.02, (240, 236, 224), (218, 212, 200))
km.vessel((0.64, -0.15, 1.60), 0.08, 0.09, 0.012, 0.02, (124, 168, 168), (104, 146, 146))
km.solid((-1.04, -0.63, 0), (1.04, 0, 0.90))
kit_s.occupies((-1.04, -0.63, 0), (1.04, 0, 1.80))
km.make()
sets.tap(p, (-5.76, Y_BACK - 0.16, F + 0.90), 270, seed=21)

# Compact retro seafoam mini-fridge beside counter (x=-4.44, y=4.22)
fr = sets.Set(p, 'mini fridge', (-4.44, Y_BACK, F), 270, 22)
fr.mesh.box((-0.28, -0.56, 0.0), (0.28, -0.02, 0.86), PAINT_T, (132, 178, 172))
fr.mesh.box((-0.26, -0.58, 0.08), (0.26, -0.56, 0.82), PAINT_T, (144, 188, 182))
fr.mesh.box((0.16, -0.61, 0.50), (0.20, -0.575, 0.68), STEEL, (214, 218, 222))
fr.mesh.solid((-0.28, -0.58, 0), (0.28, 0, 0.86))
fr.occupies((-0.28, -0.58, 0), (0.28, 0, 0.90))
fr.mesh.make()

# Small coastal breakfast table & two wooden chairs (1720, front -y) near NW alcove
bt = sets.Set(p, 'breakfast table', (-5.65, 2.38, F), 270, 23)
btm = bt.mesh
btm.box((-0.38, -0.38, 0.70), (0.38, 0.38, 0.74), WOOD_T, (226, 206, 174))
btm.box((-0.32, -0.32, 0.65), (0.32, 0.32, 0.70), PAINT_T, WHITEWASH)
for lx in (-0.30, 0.25):
    for ly in (-0.30, 0.25):
        btm.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.65), PAINT_T, WHITEWASH)
# Fruit bowl & small shell on breakfast table
btm.vessel((0.02, 0.04, 0.74), 0.07, 0.12, 0.014, 0.04, (240, 234, 220), (222, 212, 194))
btm.rod((0.0, 0.05, 0.79), (0.0, 0.05, 0.84), 0.04, PAINT_T, (226, 146, 62), sides=8)
btm.rod((0.06, 0.02, 0.79), (0.06, 0.02, 0.84), 0.036, PAINT_T, (218, 198, 72), sides=8)
btm.solid((-0.38, -0.38, 0), (0.38, 0.38, 0.74))
bt.occupies((-0.38, -0.38, 0), (0.38, 0.38, 0.85))
btm.make()
sets.cup(p, (-5.44, 2.22, F + 0.74), 190, (242, 236, 222), mug=True, seed=24)
# Chairs facing straight across the table along X (west/east so clear of counter & hammock!)
prop(1720, -6.36, 2.38, 0)
prop(1720, -4.94, 2.38, 180)

# 6. Shell Collection Shelf & Vintage Wooden Radio Console (against partition wall x=PX_W)
sh = sets.Set(p, 'shell shelf', (PX_W, 3.25, F), 180, 30)
shm = sh.mesh
shm.box((-0.82, -0.36, 0.0), (0.82, -0.02, 0.06), WOOD_T, (192, 166, 134))
for ux in (-0.80, 0.76):
    shm.box((ux, -0.36, 0.0), (ux + 0.04, -0.02, 1.72), WOOD_T, (196, 170, 136))
for sz in (0.44, 0.88, 1.32, 1.70):
    shm.box((-0.80, -0.35, sz), (0.80, -0.02, sz + 0.035), WOOD_T, (214, 190, 156))
# Seashells, coral, sand jars & folded towels across shelves
shell_cluster(shm, -0.50, -0.18, 1.355, scale=1.0)
shell_cluster(shm, 0.42, -0.18, 1.355, scale=0.92)
shm.rod((0.0, -0.18, 1.355), (0.0, -0.18, 1.54), 0.06, PAINT_T, (216, 206, 182), sides=10)   # sand jar
shm.rod((-0.24, -0.18, 1.355), (-0.24, -0.18, 1.49), 0.055, PAINT_T, (112, 168, 164), sides=10)  # sea glass jar
# Folded beach towels on bottom shelf
shm.box((-0.68, -0.30, 0.06), (-0.18, -0.06, 0.14), TOWEL_T, (255, 255, 255), fit=True)
shm.box((-0.66, -0.28, 0.14), (-0.20, -0.08, 0.22), PAINT_T, (218, 148, 122))
shm.box((0.12, -0.30, 0.06), (0.64, -0.06, 0.16), CURT_T, (132, 174, 172))
# Weathered surfbooks on middle shelf
for i, (bw, bh, col) in enumerate(((0.04, 0.24, (74, 120, 142)), (0.035, 0.22, (206, 114, 88)),
                                   (0.045, 0.26, (218, 192, 122)), (0.035, 0.23, (104, 146, 134)), (0.04, 0.25, (64, 92, 112)))):
    bx = 0.22 + i * 0.048
    shm.box((bx, -0.28, 0.475), (bx + bw, -0.06, 0.475 + bh), PAINT_T, col)
shell_cluster(shm, -0.35, -0.18, 0.475, scale=0.85)
# Vintage wooden tabletop radio on shelf at z=0.915 (front faces -x into living room!)
shm.box((-0.26, -0.30, 0.915), (0.26, -0.08, 1.135), WOOD_T, (162, 112, 72))
shm.box((-0.23, -0.312, 0.945), (0.08, -0.295, 1.105), CURT_T, (214, 200, 170))             # cloth speaker grille
shm.box((0.11, -0.312, 1.04), (0.23, -0.295, 1.095), PAINT_T, (42, 54, 60))                 # amber tuning dial
shm.box((0.12, -0.316, 1.062), (0.22, -0.308, 1.072), PAINT_T, (238, 196, 112))
shm.rod((0.14, -0.32, 0.98), (0.14, -0.30, 0.98), 0.022, STEEL, (198, 202, 206), sides=8)
shm.rod((0.21, -0.32, 0.98), (0.21, -0.30, 0.98), 0.022, STEEL, (198, 202, 206), sides=8)
shm.rod((0.18, -0.16, 1.135), (0.24, -0.16, 1.30), 0.005, STEEL, (206, 210, 214), sides=6)  # antenna
shm.solid((-0.82, -0.36, 0), (0.82, 0, 1.72))
sh.occupies((-0.82, -0.36, 0), (0.82, 0, 1.78))
shm.make()

# Small potted plant in corner next to back window & sea-glass bottles on back windowsill
prop(2253, -1.94, 4.18, 180)
sg = sets.Set(p, 'window bottles', (-3.03, Y_BACK, F), 270, 31)
for bx, col, bh in ((-0.46, (86, 168, 164), 0.22), (-0.28, (206, 146, 68), 0.18), (-0.12, (142, 192, 152), 0.24)):
    sg.mesh.rod((bx, 0.02, BWIN_SILL - F + 0.015), (bx, 0.02, BWIN_SILL - F + 0.015 + bh * 0.65), 0.036, PAINT_T, col, sides=8)
    sg.mesh.rod((bx, 0.02, BWIN_SILL - F + 0.015 + bh * 0.65), (bx, 0.02, BWIN_SILL - F + 0.015 + bh), 0.014, PAINT_T, col, sides=8)
shell_cluster(sg.mesh, 0.34, 0.02, BWIN_SILL - F + 0.015, scale=0.80)
sg.mesh.make()

# Faded real beach photographs framed in driftwood on whitewashed walls
sets.picture(p, (PX_W, 1.85, F), 180, image=PHOTO1, width=0.82, height=0.52, z=1.64, mount=0.035, frame=DRIFTWOOD)
sets.picture(p, (PX_W, 0.90, F), 180, image=PHOTO2, width=0.68, height=0.44, z=1.52, mount=0.03, frame=PINE)
sets.picture(p, (X_NW, 3.05, F), 0, image=PHOTO3, width=0.84, height=0.54, z=1.58, mount=0.035, frame=DRIFTWOOD)
sets.picture(p, (X_RETURN, -2.28, F), 180, image=PHOTO4, width=0.48, height=0.34, z=1.55, mount=0.025, frame=DRIFTWOOD)

# 3 vintage surfboards hanging under the living room ceiling (well above head height: z=-0.92 = 2.22 m!)
hang_board('living board 1', -3.20, 0.95, H - 0.34, 2.38, 0.56, BOARD1_T, fins=1)
hang_board('living board 2', -4.25, 1.55, H - 0.36, 2.04, 0.52, BOARD2_T, fins=2)
hang_board('living board 3', -2.05, 1.85, H - 0.34, 2.20, 0.54, BOARD3_T, fins=1)

# ---------------------------------------------------------------------------------------------------- ENTRY & DRIPPING WETSUIT (SE)
# Doormat just inside front door
dm_s = sets.Set(p, 'doormat', (DOOR_C, -2.36, F), 270, 40)
dm_s.mesh.face([(-0.48, -0.32, 0.006), (0.48, -0.32, 0.006), (0.48, 0.32, 0.006), (-0.48, 0.32, 0.006)],
               (0, 0, 1), MAT_T, (255, 255, 255), fit=True)
dm_s.mesh.make()

# Dripping neoprene wetsuit hanging on a wooden peg-rail on east wall (x=X_EAST, y=-1.18) + drip tray & puddle!
ws = sets.Set(p, 'wetsuit wall', (X_EAST, -1.18, F), 180, 41)
wsm = ws.mesh
# Peg rail with 4 wooden pegs
wsm.box((-0.62, -0.05, 1.66), (0.62, -0.01, 1.78), WOOD_T, (186, 158, 124))
for px_l in (-0.46, -0.15, 0.16, 0.46):
    wsm.rod((px_l, -0.05, 1.72), (px_l, -0.14, 1.74), 0.016, WOOD_T, (152, 122, 86), sides=8)
# Hanging black-and-teal neoprene wetsuit (center peg px_l = -0.15)
wcx = -0.15
wsm.box((wcx - 0.17, -0.16, 1.24), (wcx + 0.17, -0.09, 1.64), PAINT_T, DARK_NEOPRENE)          # torso
wsm.box((wcx - 0.14, -0.16, 1.64), (wcx + 0.14, -0.09, 1.70), PAINT_T, DARK_NEOPRENE)          # rounded shoulders
wsm.box((wcx - 0.175, -0.162, 1.48), (wcx + 0.175, -0.088, 1.56), PAINT_T, (56, 134, 146))     # teal chest panel
wsm.box((wcx - 0.055, -0.16, 1.70), (wcx + 0.055, -0.09, 1.76), PAINT_T, DARK_NEOPRENE)        # collar resting ON peg
wsm.rod((wcx - 0.17, -0.125, 1.62), (wcx - 0.25, -0.13, 1.04), 0.052, PAINT_T, DARK_NEOPRENE, end_radius=0.036, sides=8)  # left sleeve
wsm.rod((wcx + 0.17, -0.125, 1.62), (wcx + 0.25, -0.13, 1.04), 0.052, PAINT_T, DARK_NEOPRENE, end_radius=0.036, sides=8)  # right sleeve
wsm.rod((wcx - 0.09, -0.125, 1.26), (wcx - 0.11, -0.13, 0.36), 0.072, PAINT_T, DARK_NEOPRENE, end_radius=0.044, sides=8)  # left leg
wsm.rod((wcx + 0.09, -0.125, 1.26), (wcx + 0.11, -0.13, 0.36), 0.072, PAINT_T, DARK_NEOPRENE, end_radius=0.044, sides=8)  # right leg
# Glossy teal cuff bands & water droplets dripping down!
for lx in (wcx - 0.11, wcx + 0.11):
    wsm.rod((lx, -0.13, 0.36), (lx, -0.13, 0.41), 0.046, PAINT_T, (64, 146, 158), sides=8)
for dx, dz in ((wcx - 0.11, 0.25), (wcx + 0.11, 0.18), (wcx - 0.25, 0.80), (wcx + 0.24, 0.62)):
    wsm.rod((dx, -0.13, dz), (dx, -0.13, dz - 0.025), 0.008, PAINT_T, (186, 224, 236), end_radius=0.003, sides=6)
# Striped beach towel hanging on adjacent peg (px_l = 0.46)
wsm.box((0.35, -0.14, 0.90), (0.57, -0.09, 1.74), TOWEL_T, (255, 255, 255), fit=True)
# Shallow galvanized drip tray on the sea-blue floor directly underneath wetsuit + water puddle
wsm.box((wcx - 0.30, -0.44, 0.0), (wcx + 0.30, -0.04, 0.032), STEEL, (132, 138, 144))
wsm.box((wcx - 0.27, -0.41, 0.032), (wcx + 0.27, -0.07, 0.038), PAINT_T, (44, 88, 108))  # glossy dark puddle
wsm.solid((-0.46, -0.44, 0), (0.16, 0, 0.04))
ws.occupies((-0.56, -0.44, 0), (0.58, 0, 1.78))
wsm.make()

# Low slatted wood waxing bench & rubber flip-flops in SE corner (cleanly south of wetsuit!)
bn = sets.Set(p, 'wax bench', (X_EAST, -2.26, F), 180, 42)
bnm = bn.mesh
bnm.box((-0.36, -0.34, 0.40), (0.36, -0.04, 0.44), WOOD_T, (218, 194, 158))
for lx in (-0.33, 0.27):
    bnm.box((lx, -0.32, 0.0), (lx + 0.06, -0.06, 0.40), WOOD_T, (176, 150, 118))
# Pair of flip-flops under bench + wax tub on top
for fx, col in ((-0.16, (74, 142, 158)), (-0.02, (74, 142, 158))):
    bnm.box((fx, -0.26, 0.0), (fx + 0.09, -0.08, 0.02), PAINT_T, col)
bnm.rod((0.14, -0.18, 0.44), (0.14, -0.18, 0.50), 0.045, PAINT_T, (236, 206, 78), sides=10)
bnm.solid((-0.36, -0.34, 0), (0.36, 0, 0.44))
bn.occupies((-0.36, -0.34, 0), (0.36, 0, 0.52))
bnm.make()

# Standing surfboard leaning safely in padded corner rack beside wetsuit (east wall, y=-0.38)
lb = sets.Set(p, 'leaning board', (X_EAST - 0.20, -0.38, F), 180, 43)
surfboard_mesh(lb.mesh, 0.0, 0.0, 0.0, length=2.05, width=0.50, tex=BOARD4_T, fins=1) if False else None
# Build vertical leaning surfboard cleanly (upright along z)
lbm = lb.mesh
lbm.box((-0.14, -0.06, 0.0), (0.14, 0.16, 0.10), WOOD_T, (166, 138, 106))
segs = 8
for i in range(segs):
    t0, t1 = i / segs, (i + 1) / segs
    z0, z1 = 0.04 + t0 * 1.98, 0.04 + t1 * 1.98
    w0 = max(0.06, 0.25 * math.sin(math.pi * (t0 ** 0.78)))
    w1 = max(0.03, 0.25 * math.sin(math.pi * (t1 ** 0.78)))
    y0, y1 = 0.02 + t0 * 0.14, 0.02 + t1 * 0.14
    lbm.face([(-w0, y0 - 0.025, z0), (w0, y0 - 0.025, z0), (w1, y1 - 0.025, z1), (-w1, y1 - 0.025, z1)],
             (0, -1, 0), BOARD4_T, (255, 255, 255), uv=[(0, t0), (1, t0), (1, t1), (0, t1)])
    lbm.face([(w0, y0 + 0.025, z0), (-w0, y0 + 0.025, z0), (-w1, y1 + 0.025, z1), (w1, y1 + 0.025, z1)],
             (0, 1, 0), BOARD4_T, (240, 236, 228), uv=[(1, t0), (0, t0), (0, t1), (1, t1)])
lbm.solid((-0.24, -0.06, 0), (0.24, 0.18, 2.02))
lb.occupies((-0.24, -0.06, 0), (0.24, 0.18, 2.05))
lbm.make()

# Chalkboard tide & rule board on south face of workshop partition wall (y=PY_S, x=1.96)
sets.picture(p, (1.96, PY_S, F), 270, image=CHALK_T if False else Image.fromarray(np.asarray(chalk)),
             width=1.08, height=0.54, z=1.52, mount=0.0, frame=PINE)

# ---------------------------------------------------------------------------------------------------- BOARD-SHAPING WORKSHOP (NE)
# Soft pale white foam dust & shavings patch directly under the central shaping stand
fd = sets.Set(p, 'foam dust', (0.86, 2.58, F), 270, 50)
fd.mesh.face([(-1.05, -1.42, 0.005), (1.05, -1.42, 0.005), (1.05, 1.42, 0.005), (-1.05, 1.42, 0.005)],
             (0, 0, 1), DUST_T, (255, 255, 255), fit=True)
fd.mesh.make()

# Central Shaping Stand: 2 wooden sawhorse trestles + sculpted 2.45 m polyurethane foam blank!
st_s = sets.Set(p, 'shaping stand', (0.86, 2.60, F), 270, 51)
stm = st_s.mesh
for ty in (-0.80, 0.80):
    stm.box((-0.34, ty - 0.04, 0.78), (0.34, ty + 0.04, 0.86), WOOD_T, (186, 152, 110))
    stm.box((-0.36, ty - 0.05, 0.86), (0.36, ty + 0.05, 0.885), PAINT_T, (72, 126, 146))   # padded blue carpet top
    for lx in (-0.28, 0.28):
        stm.rod((lx, ty, 0.80), (lx * 1.18, ty - 0.22, 0.0), 0.028, WOOD_T, (172, 138, 98), sides=6)
        stm.rod((lx, ty, 0.80), (lx * 1.18, ty + 0.22, 0.0), 0.028, WOOD_T, (172, 138, 98), sides=6)
# Sculpted white polyurethane foam blank resting on padded sawhorses (rocker-following stringer!)
surfboard_mesh(stm, 0.0, 0.0, 0.885, length=2.45, width=0.58, tex=BLANK_T, fins=0)
for i in range(10):
    t0, t1 = i / 10.0, (i + 1) / 10.0
    y0, y1 = (t0 - 0.5) * 2.45, (t1 - 0.5) * 2.45
    r0 = 0.065 * ((t0 - 0.45) * 2.0) ** 2
    r1 = 0.065 * ((t1 - 0.45) * 2.0) ** 2
    stm.box((-0.008, y0, 0.885 + min(r0, r1) + 0.002), (0.008, y1, 0.885 + max(r0, r1) + 0.056), WOOD_T, (148, 108, 66))
stm.solid((-0.34, -1.22, 0), (0.34, 1.22, 0.98))
st_s.occupies((-0.36, -1.22, 0), (0.36, 1.22, 1.00))
stm.make()

# Shaper's timber workbench along east workshop wall (x=X_EAST, y=0.80..4.10)
wb_s = sets.Set(p, 'workbench', (X_EAST, 2.48, F), 180, 52)
wbm = wb_s.mesh
wbm.box((-1.62, -0.56, 0.84), (1.62, -0.02, 0.90), WOOD_T, (206, 174, 130))
for lx in (-1.54, 0.0, 1.48):
    for ly in (-0.50, -0.08):
        wbm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.84), WOOD_T, (168, 138, 102))
wbm.box((-1.54, -0.48, 0.20), (1.54, -0.06, 0.24), WOOD_T, (186, 156, 120))
# Resin tins, hardener bottle, sanding blocks, planer, masking tape rolls & toolbox!
for cx, ch, col in ((-1.20, 0.20, (74, 126, 146)), (-0.98, 0.16, (214, 186, 78)), (-0.78, 0.19, (192, 92, 74))):
    wbm.rod((cx, -0.26, 0.90), (cx, -0.26, 0.90 + ch), 0.068, STEEL, col, sides=10)
    wbm.rod((cx, -0.26, 0.90 + ch), (cx, -0.26, 0.90 + ch + 0.015), 0.070, STEEL, (198, 202, 206), sides=10)
# Hand planer (yellow/blue) & foam sanding block
wbm.box((-0.44, -0.38, 0.90), (-0.18, -0.24, 0.99), PAINT_T, (64, 118, 148))
wbm.box((-0.38, -0.35, 0.99), (-0.24, -0.27, 1.04), PAINT_T, (232, 194, 72))
wbm.box((-0.02, -0.36, 0.90), (0.16, -0.26, 0.95), PAINT_T, (226, 212, 178))
# Masking tape rolls
for tx in (0.34, 0.50):
    wbm.rod((tx, -0.30, 0.90), (tx, -0.30, 0.945), 0.055, PAINT_T, (234, 222, 182), sides=10)
# Red metal toolbox on north end of workbench
wbm.box((0.92, -0.44, 0.90), (1.38, -0.20, 1.08), PAINT_T, (168, 66, 54))
wbm.box((1.06, -0.34, 1.08), (1.24, -0.30, 1.13), STEEL, (198, 202, 206))
# Wall shelf above workbench with paint/resin supplies
wbm.box((-1.42, -0.28, 1.56), (1.42, -0.02, 1.60), WOOD_T, (198, 168, 128))
for bx in (-1.15, 0.0, 1.15):
    wbm.box((bx - 0.025, -0.24, 1.44), (bx + 0.025, -0.02, 1.56), STEEL, (76, 82, 88))
# Roll of fiberglass cloth & extra resin tins on upper shelf
wbm.rod((-1.05, -0.14, 1.68), (-0.25, -0.14, 1.68), 0.075, CURT_T, (240, 238, 232), sides=10)
for cx, col in ((0.22, (214, 210, 198)), (0.48, (88, 134, 148)), (0.74, (206, 126, 82))):
    wbm.rod((cx, -0.14, 1.60), (cx, -0.14, 1.78), 0.062, STEEL, col, sides=10)
wbm.solid((-1.62, -0.58, 0), (1.62, 0, 0.90))
wb_s.occupies((-1.62, -0.58, 0), (1.62, 0, 1.82))
wbm.make()

# Spare raw foam blanks & wooden peg rack flat against west workshop partition wall (x=PX_E)
brk = sets.Set(p, 'blank rack', (PX_E, 2.58, F), 0, 53)
brm = brk.mesh
# With facing=0, Set local -y points +x (into workshop) and local x runs along building y (N-S along wall!)
for ux in (-0.78, 0.78):
    brm.box((ux - 0.03, -0.08, 0.0), (ux + 0.03, -0.02, 1.88), WOOD_T, (176, 148, 114))
    for pz in (0.46, 1.08):
        brm.rod((ux, -0.06, pz), (ux, -0.34, pz + 0.05), 0.022, WOOD_T, (164, 136, 102), sides=6)
# 2 raw uncut white foam blanks resting horizontally on pegs along the wall (slabbed rails + center stringer!)
for pz in (0.50, 1.12):
    brm.box((-1.16, -0.30, pz), (1.16, -0.09, pz + 0.09), BLANK_T, (248, 246, 240))
    brm.box((-1.16, -0.205, pz), (1.16, -0.185, pz + 0.093), WOOD_T, (152, 112, 68))
brm.solid((-1.18, -0.34, 0), (1.18, 0.0, 1.25))
brk.occupies((-1.18, -0.36, 0), (1.18, 0.0, 1.90))
brm.make()

# Back workshop corner: sanding bucket, broom leaning cleanly, cardboard box of glass cloth
bc_s = sets.Set(p, 'workshop corner', (2.15, Y_BACK, F), 270, 54)
bcm = bc_s.mesh
# Dusty cardboard box
bcm.box((-0.52, -0.44, 0.0), (-0.06, -0.06, 0.36), WOOD_T, (188, 158, 114))
# Galvanized bucket with sanding water
bcm.vessel((0.18, -0.26, 0.0), 0.32, 0.16, 0.012, 0.22, (164, 170, 176), (112, 136, 146))
# Push broom leaning in NE corner
bcm.box((0.36, -0.34, 0.0), (0.58, -0.24, 0.08), WOOD_T, (168, 136, 98))
bcm.rod((0.47, -0.29, 0.08), (0.52, -0.08, 1.48), 0.016, WOOD_T, (192, 162, 120), sides=6)
bcm.solid((-0.52, -0.44, 0), (0.58, 0, 0.38))
bc_s.occupies((-0.52, -0.44, 0), (0.58, 0, 1.50))
bcm.make()

# Blueprint poster on back workshop wall
sets.picture(p, (0.86, Y_BACK, F), 270, image=Image.fromarray(np.asarray(bp)),
             width=1.22, height=0.61, z=1.62, mount=0.0, frame=PINE_DARK)

# 2 finished surfboards hanging under the workshop ceiling!
hang_board('shop board 1', 0.15, 2.55, H - 0.33, 2.15, 0.52, BOARD2_T, fins=1)
hang_board('shop board 2', 1.55, 2.65, H - 0.35, 2.08, 0.50, BOARD4_T, fins=3)

# ---------------------------------------------------------------------------------------------------- PAPER LAMPS
paper_lamp('lamp living 1', -3.05, 0.50, drop=0.58, radius=0.23)
paper_lamp('lamp living 2', -5.65, 2.42, drop=0.56, radius=0.21)
paper_lamp('lamp entry', 0.72, -1.25, drop=0.56, radius=0.21)
paper_lamp('lamp workshop', 0.86, 2.60, drop=0.52, radius=0.22)

# ---------------------------------------------------------------------------------------------------- MUSIC (K-Jah West reggae/dub!)
# Proposed for CanalHouseLS (Los Santos, Verona Beach — no other LS place in BRIEF.md plays K-Jah West)
music.add(p, 'radio', (PX_W - 0.30, 3.25, F + 1.02), 'K-Jah West', hours=(8, 22), volume=0.45, reach=13, doors=[front_door])

# ---------------------------------------------------------------------------------------------------- PEOPLE (3 residents/regulars via life.Home)
h = life.Home(p, radius=45)
h.away_during('CPRACE')
h.point('street', DOOR_C, -10.80, -2.86)     # straight out through picket fence gate onto wide sidewalk!
h.point('gate', DOOR_C, -5.80, -3.06)
h.point('door_in', DOOR_C, -2.05, F)
h.point('entry', DOOR_C, -0.85, F)
h.point('wetsuit_pt', 1.72, -1.18, F)
h.point('live_door', -1.55, -0.85, F)
h.point('live_south', -3.00, -0.85, F)
h.point('live_east', -1.62, 1.32, F)
h.point('sofa_front', -3.00, 1.32, F)
h.point('shell_pt', -1.85, 3.25, F)
h.point('live_north', -3.65, 3.45, F)
h.point('kitchen_pt', -5.65, 3.35, F)
h.point('shop_door', 0.52, 0.90, F)
h.point('shop_sw', -0.08, 1.00, F)
h.point('shop_se', 1.68, 1.00, F)
h.point('shop_west', -0.08, 2.55, F)
h.point('shop_east', 1.68, 2.55, F)

h.link('street', 'gate', 'door_in', 'entry')
h.link('entry', 'wetsuit_pt')
h.link('entry', 'live_door', 'live_south')
h.link('live_door', 'live_east', 'sofa_front')
h.link('live_east', 'shell_pt', 'live_north', 'kitchen_pt')
h.link('entry', 'shop_door', 'shop_se', 'shop_east')
h.link('shop_door', 'shop_sw', 'shop_west')

# Out-of-sight away points along the wide sidewalk straight left and right from 'street'
h.away(-13.5, -10.80, -2.82)
h.away(13.5, -10.80, -3.20)

# Spots with real positions & headings (facing the thing they use!)
h.spot('shape_east', 'shop_east', (1.68, 2.55), (-1, 0), 'look', F)
h.spot('shape_west', 'shop_west', (-0.08, 2.55), (1, 0), 'stand', F)
h.spot('bench_work', 'shop_east', (1.68, 2.95), (1, 0), 'stand', F)
h.spot('check_blanks', 'shop_west', (-0.08, 2.15), (-1, 0), 'look', F)
h.spot('sofa_sit', 'sofa_front', (-3.00, 2.18), (0, -1), 'sit', F, up=0.04)
h.spot('shells_look', 'shell_pt', (-1.85, 3.25), (1, 0), 'look', F)
h.spot('radio_listen', 'shell_pt', (-1.85, 3.05), (1, 0), 'stand', F)
h.spot('kitchen_wash', 'kitchen_pt', (-5.76, 3.38), (0, 1), 'wash', F)
h.spot('wetsuit_check', 'wetsuit_pt', (1.72, -1.18), (1, 0), 'look', F)
h.spot('entry_chat', 'entry', (0.75, -0.75), (-1, 0), 'talk', F)
h.spot('live_chat', 'live_south', (-2.95, -0.85), (0, 1), 'talk', F)

# 3 people: board-shaper (154 WMYBE), beach housemate (90 WFYJG), surf buddy (45 HMYBE)
h.person(154, 'man', {0: 'out', 7: 'kitchen_wash', 8: 'shape_east', 12: 'sofa_sit', 14: 'shape_east', 18: 'shells_look', 20: 'live_chat', 22: 'out'})
h.person(90, 'woman', {0: 'out', 8: 'radio_listen', 10: 'kitchen_wash', 12: 'out', 15: 'sofa_sit', 17: 'wetsuit_check', 19: 'out'})
h.person(45, 'man', {0: 'out', 9: 'check_blanks', 11: 'entry_chat', 13: 'out', 16: 'bench_work', 19: 'shape_west', 21: 'out'})

# ---------------------------------------------------------------------------------------------------- zone, openings & goals
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X_NW, Y_DOOR, F - 0.3), *local(X_EAST, Y_BACK, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.CanalHouseLS]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

p.street = local(DOOR_C, -5.8, -3.0)
p.opening((DOOR_X0 + 0.03, -3.031, F), (DOOR_X1 - 0.03, Y_DOOR, DOOR_HEAD - 0.03), axis=1)
p.opening((CWIN_X0, CWIN_Y0, CWIN_SILL), (CWIN_X1, Y_WIN, CWIN_HEAD), axis=1)
p.opening((CWIN_X0, CWIN_Y0, CWIN_SILL), (X_WIN, CWIN_Y1, CWIN_HEAD), axis=0)
p.opening((BWIN_X0, Y_BACK, BWIN_SILL), (BWIN_X1, 4.695, BWIN_HEAD), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (DOOR_C, -2.05),
    'entry': (DOOR_C, -0.85),
    'wetsuit': (1.72, -1.25),
    'living doorway': (-1.55, -0.85),
    'living middle': (-2.85, -0.75),
    'coffee table': (-2.85, 1.12),
    'shell shelf': (-1.85, 3.25),
    'kitchenette': (-5.65, 3.32),
    'breakfast table': (-4.25, 2.38),
    'workshop doorway': (0.52, 0.90),
    'shaping blank west': (-0.02, 2.55),
    'shaping blank east': (1.66, 2.55),
    'workbench': (1.68, 2.95),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_C, -2.05, F + 1.65), (DOOR_C, -0.85, F + 1.65), (1.72, -1.25, F + 1.65),
    (-1.55, -0.85, F + 1.65), (-2.85, -0.75, F + 1.65), (-2.85, 1.12, F + 1.65),
    (-1.85, 3.25, F + 1.65), (-5.65, 3.32, F + 1.65), (-4.25, 2.38, F + 1.65),
    (0.52, 0.90, F + 1.65), (-0.02, 2.55, F + 1.65), (1.66, 2.55, F + 1.65),
    (-3.20, 3.80, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=74, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-2.2, -13.5, -1.3), (-0.6, -2.2, -1.6), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-2.0, 0.9, 13.5), (-2.0, 0.92, F), (1280, 800), 50, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-1.35, -1.05, F + 1.62), (-4.75, 1.75, F + 1.15), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-0.45, 0.55, F + 1.62), (1.35, 3.25, F + 1.05), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    entry_v = look((-0.35, -2.25, F + 1.55), (2.45, -1.15, F + 1.15), (1280, 800), 78)
    entry_v.save(os.path.join(folder, 'entry.png'))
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
