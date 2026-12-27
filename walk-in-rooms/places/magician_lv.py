"""The run-down Las Venturas bungalow of Mervin the Marvelous, a retired stage magician (shabbyhouse01_lvs at 982, 1877).

An L-shaped 1950s stucco bungalow that looks like an ordinary, faded west Las Venturas home where an old performer lives:
- Real worn game textures throughout: faded beige wallpaper in the lounge, pale sage stained plaster in the back room,
  worn dark floorboards, muted off-white plaster ceiling, a faded vintage rug, and ordinary oatmeal-beige curtains.
- Entry lounge with a tired chevron sofa facing a 1992 CRT television on a wooden credenza, mismatched lamps with plain
  aged shades, a worn bookshelf, a quiet brass-and-iron doves' cage by the front window, and one framed show poster.
- Back room through a plain cased archway: a plain wooden storage cupboard beside a worn stage trunk holding one old
  top hat, two more faded framed posters, a card practice table with two mismatched chairs, and a wooden sideboard.

Because shabbyhouse01_lvs appears multiple times in Las Venturas, this building gets its own model number via [Map] Swap=.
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
import scene
import sets
import txd
from place import Place

p = Place('MagicianLV', 'shabbyhouse01_lvs', (982, 1877), 102040, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of shabbyhouse01_lvs (rotated 180 deg in world: local -x faces east street, +y faces south):
# Flat concrete slab (heliconcrete) at z = -1.883; roof soffit at z = 1.336..1.391.
F, H = -1.82, 1.24               # 6.3 cm above slab -1.883; 3.06 m ceiling below roof soffit
# L-shaped front portion of the house (rear west closed off cleanly to stay cozy, no empty halls):
X_E_A = -1.03                    # inner east front wall of Wing A (outer at -1.227)
X_E_B = -3.72                    # inner east front wall of Wing B (outer at -3.922)
X_W = 3.25                       # inner west back wall (both wings)
Y_N = -7.72                      # inner north wall (outer at -7.922)
Y_STUB = -0.41                   # inner north wall of projecting Wing B (outer at -0.609)
Y_ARCH = -0.45                   # divider line between Wing A (entry/lounge) and Wing B (back room)
Y_S = 4.55                       # inner south wall (cuts cleanly between front win2 and untouched win1)

# Exact painted door & window openings measured from badhousewall03_256 and badhousewall04_256:
DOOR_RAW = (-2.38, -1.10, 0.935)         # full painted door frame on x=-1.227
DOOR_Y0, DOOR_Y1 = -2.22, -1.27          # exact 0.95 m opening for 'worn' door leaf
DOOR_C = (DOOR_Y0 + DOOR_Y1) / 2         # -1.745
DOOR_HEAD = F + 2.10                     # 0.28

WIN_SM = (-4.58, -3.46, -0.27, 0.91)     # small front window on x=-1.227 (high sill F+1.55)
WIN_LG = (-7.24, -5.70, -0.73, 0.91)     # large front window on x=-1.227 (sill F+1.09)
WIN_RANCH = (0.06, 3.97, -0.03, 1.10)    # wide front ranch window on x=-3.922 (sill F+1.79)
# Exterior window AC unit sits at x=-4.57..-3.922, y=0.141..2.047, z=-0.016..0.609 inside WIN_RANCH.
AC_Y0, AC_Y1, AC_Z0, AC_Z1 = 0.14, 2.05, -0.02, 0.61

# ---------------------------------------------------------------------------------------------------- textures
rng = np.random.RandomState(1992)


def font(size, name='georgiab'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# Real GTA:SA house interior textures (calm, worn, authentic 2004 Rockstar look)
WALL_A_T = p.texture('ah_wpaper12', like=('sweetsmain', 'ah_wpaper12'))              # faded beige vintage wallpaper
# Crop off the baked baseboard stripe (bottom 20 px) from ah_dirtywalls8bit2 so stained sage plaster tiles seamlessly
_sage_arr = txd.image('sweetsmain', 'ah_dirtywalls8bit2')[:108, :, :3]
WALL_B_T = p.texture('ml_sage', Image.fromarray(_sage_arr).resize((128, 128), Image.Resampling.BILINEAR), plain=True)
FLOOR_T = p.texture('ab_wood1', like=('sweetsmain', 'ab_wood1'))                     # worn dark wood floorboards
CEIL_T = p.texture('wall6', like=('sfhss2', 'wall6'))                                # muted off-white plaster ceiling
WOOD_T = p.texture('mp_diner_woodwall', like=('carlslounge', 'mp_diner_woodwall'))   # worn wood panelling / cupboard
WOOD_FLAT_T = p.texture('mp_diner_wood', like=('carlslounge', 'mp_diner_wood'))      # worn smooth brown wood
# Desaturate & age bdup_rug so it reads as a faded dusty 1970s living-room rug instead of bright pink
_rug_arr = txd.image('lee_bdupsflat', 'bdup_rug')[..., :3].astype(float)
_rug_g = _rug_arr.mean(axis=2, keepdims=True)
_rug_arr = (_rug_arr * 0.42 + _rug_g * 0.58) * np.array([0.86, 0.78, 0.70])
RUG_T = p.texture('ml_rug', Image.fromarray(np.clip(_rug_arr, 0, 255).astype(np.uint8)), plain=True)

# Plain slightly mottled tintable surface for small trim, shades, books & props
PAINT_T = p.texture('ml_paint', Image.fromarray(np.clip(rng.normal(224, 4, (64, 64, 1)).repeat(3, 2), 0, 255).astype(np.uint8)), plain=True)

# Ordinary old faded oatmeal-beige cotton/linen curtain texture
cur = np.zeros((128, 128, 3), float)
xs = np.linspace(0, 2 * math.pi * 5, 128)
fold = 0.80 + 0.20 * np.sin(xs)
cur[:, :, 0] = 176 * fold
cur[:, :, 1] = 166 * fold
cur[:, :, 2] = 144 * fold
# Subtle woven linen cross-grain & slight age yellowing toward bottom edge
cur += rng.normal(0, 3.2, (128, 128, 1))
cur[::4, :, :] -= 3.5
CURTAIN_T = p.texture('ml_curtain', Image.fromarray(np.clip(cur, 0, 255).astype(np.uint8)), plain=True)

# Faded worn wool baize cloth for the card practice table (muted sage/grey-green, not bright emerald)
felt = np.zeros((128, 128, 3), float)
felt[:, :] = (76, 94, 78)
felt += rng.normal(0, 4.5, (128, 128, 1))
FELT_T = p.texture('ml_felt', Image.fromarray(np.clip(felt, 0, 255).astype(np.uint8)), plain=True)

# Plain dark ribbed doormat
mat = Image.new('RGB', (64, 64), (66, 56, 48))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(44, 38, 32))
MAT_T = p.texture('ml_mat', mat, plain=True)

# Worn brown leather/canvas stage trunk with muted old travel stickers
tk = Image.new('RGB', (256, 128), (78, 56, 44))
dtk = ImageDraw.Draw(tk)
dtk.rectangle((0, 0, 255, 127), outline=(128, 108, 72), width=6)
for sx in (52, 192):
    dtk.rectangle((sx, 0, sx + 12, 127), fill=(62, 42, 30))
    dtk.rectangle((sx + 2, 54, sx + 10, 72), outline=(156, 134, 86), width=2)
# Faded vintage travel stickers
dtk.rectangle((78, 26, 138, 56), fill=(176, 158, 118), outline=(112, 64, 54), width=2)
dtk.text((108, 41), 'LV 74', font=font(16, 'arialbd'), fill=(64, 48, 40), anchor='mm')
dtk.ellipse((124, 62, 182, 100), fill=(96, 114, 118), outline=(196, 186, 162), width=2)
dtk.text((153, 81), 'RENO', font=font(14, 'arialbd'), fill=(214, 206, 186), anchor='mm')
tk_arr = np.asarray(tk, float) + rng.normal(0, 4.5, (128, 256, 1))
TRUNK_T = p.texture('ml_trunk', Image.fromarray(np.clip(tk_arr, 0, 255).astype(np.uint8)))

# Three faded, sun-aged framed posters from Mervin's old shows
CREAM = (206, 196, 174)
GOLD_M = (176, 150, 102)
MUTED_RED = (132, 74, 68)
SLATE_BG = (66, 72, 82)
SAGE_BG = (76, 94, 88)
UMBER_BG = (88, 72, 58)


def make_poster(name, bg, accent, title_lines, subtitle, foot, motif):
    img = Image.new('RGB', (256, 512), bg)
    dp = ImageDraw.Draw(img)
    dp.rectangle((8, 8, 247, 503), outline=accent, width=5)
    dp.rectangle((18, 18, 237, 493), outline=CREAM, width=2)
    y = 68
    for txt, sz, col in title_lines:
        dp.text((128, y), txt, font=font(sz, 'georgiab'), fill=col, anchor='mm')
        y += sz + 14
    if motif == 'hat':
        dp.rectangle((86, 250, 170, 326), fill=(44, 42, 46), outline=accent, width=2)
        dp.rectangle((62, 322, 194, 340), fill=(44, 42, 46), outline=accent, width=2)
        dp.rectangle((86, 304, 170, 322), fill=MUTED_RED)
        dp.line((150, 260, 204, 202), fill=CREAM, width=6)
        dp.line((196, 210, 208, 198), fill=(42, 38, 38), width=6)
        for sx, sy in ((64, 224), (192, 272), (92, 202), (168, 192)):
            dp.ellipse((sx - 4, sy - 4, sx + 4, sy + 4), fill=accent)
    elif motif == 'doves':
        dp.ellipse((74, 226, 172, 306), fill=CREAM, outline=accent, width=2)
        dp.polygon([(148, 246), (208, 200), (180, 264)], fill=CREAM)
        dp.polygon([(82, 258), (40, 222), (76, 290)], fill=(182, 176, 160))
        dp.ellipse((74, 226, 96, 248), fill=CREAM)
        dp.polygon([(74, 238), (60, 240), (74, 244)], fill=accent)
        dp.ellipse((80, 233, 85, 238), fill=(44, 40, 38))
        for sx, sy in ((54, 326), (190, 320), (128, 344)):
            dp.ellipse((sx - 5, sy - 5, sx + 5, sy + 5), fill=accent)
    else:
        dp.line((40, 198, 216, 198), fill=accent, width=5)
        dp.polygon([(40, 198), (96, 198), (62, 346), (40, 346)], fill=MUTED_RED)
        dp.polygon([(216, 198), (160, 198), (194, 346), (216, 346)], fill=MUTED_RED)
        dp.text((128, 274), '1978', font=font(44, 'georgiab'), fill=accent, anchor='mm')
    dp.text((128, 404), subtitle, font=font(17, 'arialbd'), fill=CREAM, anchor='mm')
    dp.line((38, 430, 218, 430), fill=accent, width=2)
    dp.text((128, 456), foot, font=font(14, 'arialbd'), fill=accent, anchor='mm')
    # Desaturate slightly & add soft aging grain so posters look 20 years old
    arr = np.asarray(img, float)
    grey = arr.mean(axis=2, keepdims=True)
    arr = arr * 0.68 + grey * 0.32
    arr = arr * 0.88 + 14.0 + rng.normal(0, 4.5, (512, 256, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)))


POSTER1 = make_poster('ml_poster1', SLATE_BG, GOLD_M,
                      [('MERVIN', 36, GOLD_M), ('THE MARVELOUS', 22, CREAM)],
                      'STARLIGHT LOUNGE', 'LAS VENTURAS - NIGHTLY', 'hat')
POSTER2 = make_poster('ml_poster2', SAGE_BG, GOLD_M,
                      [('VANISHING', 28, GOLD_M), ('DOVES!', 34, CREAM)],
                      'FEATS OF LEGERDEMAIN', 'MATINEE AT 2 PM', 'doves')
POSTER3 = make_poster('ml_poster3', UMBER_BG, GOLD_M,
                      [('FAREWELL', 30, CREAM), ('CURTAIN CALL', 22, GOLD_M)],
                      'GOLDEN PALMS ROOM', 'THANKS FOR THE APPLAUSE', 'curtain')

# September 1992 wall calendar (plain muted brown header)
cal = Image.new('RGB', (256, 256), (222, 214, 194))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 70), fill=(96, 82, 68))
dc.text((128, 28), 'LAS VENTURAS', font=font(20, 'georgiab'), fill=(224, 206, 168), anchor='mm')
dc.text((128, 52), 'SEPTEMBER 1992', font=font(17, 'arialbd'), fill=(230, 224, 208), anchor='mm')
for i, ch in enumerate(('S', 'M', 'T', 'W', 'T', 'F', 'S')):
    dc.text((22 + i * 35, 88), ch, font=font(14, 'arialbd'), fill=(128, 62, 56) if i == 0 else (58, 52, 48), anchor='mm')
dc.line((10, 102, 246, 102), fill=(150, 138, 120), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 2:  # Sept 1, 1992 was a Tuesday
            continue
        if day > 30:
            break
        x, y = 22 + c * 35, 118 + r * 22
        if day == 19:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=(128, 62, 56), width=2)
        dc.text((x, y), str(day), font=font(13, 'arialbd'), fill=(48, 42, 38), anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=(92, 74, 58), width=4)
CAL_T = p.texture('ml_cal', cal)

# Aged cream louvered window AC front face
ac = Image.new('RGB', (128, 64), (192, 186, 168))
dac = ImageDraw.Draw(ac)
dac.rectangle((4, 4, 123, 59), outline=(116, 110, 96), width=3)
for y in range(10, 54, 6):
    dac.line((10, y, 86, y), fill=(68, 66, 62), width=3)
dac.rectangle((92, 10, 117, 53), fill=(168, 162, 144), outline=(104, 98, 86), width=2)
for ky in (22, 40):
    dac.ellipse((98, ky - 5, 110, ky + 5), fill=(72, 68, 64))
AC_T = p.texture('ml_ac', ac)

# Brass house number plaque
num_img = Image.new('RGB', (128, 64), (62, 48, 36))
dn = ImageDraw.Draw(num_img)
dn.rectangle((3, 3, 124, 60), outline=(178, 154, 104), width=3)
dn.text((64, 32), '194', font=font(36, 'georgiab'), fill=(192, 168, 114), anchor='mm')
NUM_T = p.texture('ml_num', num_img)

# Calm muted metal, wood & trim tones
STEEL = sets.STEEL
DARK = (40, 34, 32)
BRASS = (146, 126, 84)          # dull tarnished brass, never shiny yellow gold
IRON = (68, 64, 60)             # dark aged iron for curtain rods
WALNUT = (96, 72, 54)
SKIRT_COL = (118, 104, 88)      # plain worn beige-brown skirting
CORN_COL = (196, 188, 174)      # soft muted plaster cornice

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=(), texture=WALL_A_T, colour=(228, 222, 210), tile_sz=1.8):
    """Single full-height faded wall finish (authentic 2004 bungalow, no dado wainscoting)."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, texture, colour, tile_sz)
            z = max(z, g1)
    # Plain skirting board & subtle ceiling cornice (no dado rail, no gold trim)
    for z0, z1, col, thick in (
        (F, F + 0.10, SKIRT_COL, 0.022),
        (H - 0.05, H, CORN_COL, 0.020),
    ):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PAINT_T, col)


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


# L-shaped floor & ceiling (real worn floorboards & soft muted plaster ceiling)
flat(X_E_A, Y_N, X_W, Y_ARCH, F, True, FLOOR_T, 1.5, colour=(222, 212, 198))
flat(X_E_B, Y_ARCH, X_W, Y_S, F, True, FLOOR_T, 1.5, colour=(222, 212, 198))
# Front doorway threshold extending out to outer stucco plane so zero slit shows
flat(-1.24, DOOR_RAW[0], X_E_A, DOOR_RAW[1], F, True, FLOOR_T, 1.5, colour=(214, 204, 190))

flat(X_E_A, Y_N, X_W, Y_ARCH, H, False, CEIL_T, 1.6, light=0.92, colour=(218, 212, 198))
flat(X_E_B, Y_ARCH, X_W, Y_S, H, False, CEIL_T, 1.6, light=0.92, colour=(218, 212, 198))
m.solid((X_E_A - 0.22, Y_N, F - 0.14), (X_W, Y_ARCH + 0.02, F))
m.solid((X_E_B - 0.22, Y_ARCH - 0.02, F - 0.14), (X_W, Y_S, F))

# Exterior walls (holes exactly aligned with painted doors/windows!)
east_a_holes = [
    (DOOR_Y0, DOOR_Y1, F, DOOR_HEAD),
    (WIN_SM[0], WIN_SM[1], WIN_SM[2], WIN_SM[3]),
    (WIN_LG[0], WIN_LG[1], WIN_LG[2], WIN_LG[3]),
]
east_b_holes = [(WIN_RANCH[0], WIN_RANCH[1], WIN_RANCH[2], WIN_RANCH[3])]

# Wing A: faded beige vintage wallpaper; Wing B: faded pale sage stained plaster
wall(0, X_E_A, Y_N, Y_ARCH, 1, east_a_holes, WALL_A_T, (226, 220, 206), 1.8)
wall(0, X_E_B, Y_ARCH, Y_S, 1, east_b_holes, WALL_B_T, (218, 222, 210), 2.2)
wall(0, X_W, Y_N, Y_ARCH, -1, (), WALL_A_T, (226, 220, 206), 1.8)
wall(0, X_W, Y_ARCH, Y_S, -1, (), WALL_B_T, (218, 222, 210), 2.2)
wall(1, Y_N, X_E_A, X_W, 1, (), WALL_A_T, (226, 220, 206), 1.8)
wall(1, Y_STUB, X_E_B, X_E_A, 1, (), WALL_B_T, (218, 222, 210), 2.2)
wall(1, Y_S, X_E_B, X_W, -1, (), WALL_B_T, (218, 222, 210), 2.2)

solid_wall(0, X_E_A, Y_N, Y_ARCH, -1, east_a_holes)
solid_wall(0, X_E_B, Y_ARCH, Y_S, -1, east_b_holes)
solid_wall(0, X_W, Y_N, Y_S, 1)
solid_wall(1, Y_N, X_E_A, X_W, -1)
solid_wall(1, Y_STUB, X_E_B, X_E_A, -1)
solid_wall(1, Y_S, X_E_B, X_W, 1)

# Partition wall separating Wing A and Wing B (y = -0.45, x = -1.03..3.25) with plain cased 2.2 m opening
ARCH_X0, ARCH_X1, ARCH_H = -0.25, 1.95, F + 2.55
for ax0, ax1 in ((X_E_A - 0.02, ARCH_X0), (ARCH_X1, X_W)):
    # North face (Wing A beige wallpaper), south face (Wing B pale sage plaster) + solid thickness
    m.box((ax0, Y_ARCH - 0.075, F), (ax1, Y_ARCH, H), WALL_A_T, (226, 220, 206), solid=True)
    m.box((ax0, Y_ARCH, F), (ax1, Y_ARCH + 0.075, H), WALL_B_T, (218, 222, 210), solid=True)
    m.box((ax0, Y_ARCH - 0.088, F), (ax1, Y_ARCH + 0.088, F + 0.10), PAINT_T, SKIRT_COL)
# Transom header above the opening
m.box((ARCH_X0, Y_ARCH - 0.075, ARCH_H), (ARCH_X1, Y_ARCH, H), WALL_A_T, (226, 220, 206), solid=True)
m.box((ARCH_X0, Y_ARCH, ARCH_H), (ARCH_X1, Y_ARCH + 0.075, H), WALL_B_T, (218, 222, 210), solid=True)
# Plain painted wood archway casing (no curtains, no gold tie-backs)
for ax in (ARCH_X0, ARCH_X1 - 0.07):
    m.box((ax, Y_ARCH - 0.095, F), (ax + 0.07, Y_ARCH + 0.095, ARCH_H), PAINT_T, (148, 132, 114))
m.box((ARCH_X0 - 0.03, Y_ARCH - 0.10, ARCH_H - 0.06), (ARCH_X1 + 0.03, Y_ARCH + 0.10, ARCH_H + 0.04), PAINT_T, (148, 132, 114))

m.make()

# ---------------------------------------------------------------------------------------------------- windows, curtains & door
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 1)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 2)
FRAME_COL = (88, 78, 70)


def build_window(y0, y1, z0, z1, pane_x, inner_x, mullions=()):
    def bar(ay0, ay1, az0, az1, deep=0.035):
        frames.mesh.box((pane_x - deep, ay0, az0), (pane_x + deep, ay1, az1), PAINT_T, FRAME_COL)

    bar(y0, y1, z0, z0 + 0.045)
    bar(y0, y1, z1 - 0.045, z1)
    bar(y0, y0 + 0.045, z0, z1)
    bar(y1 - 0.045, y1, z0, z1)
    for my in mullions:
        bar(my - 0.025, my + 0.025, z0, z1, deep=0.025)
    glass.mesh.face([(pane_x, y0, z0), (pane_x, y1, z0), (pane_x, y1, z1), (pane_x, y0, z1)],
                    (1, 0, 0), 'a51_glass', (215, 224, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((pane_x - 0.02, y0, z0), (pane_x + 0.02, y1, z1))
    # Plain worn wood interior windowsill
    frames.mesh.box((inner_x, y0 - 0.06, z0 - 0.075), (inner_x + 0.075, y1 + 0.06, z0 + 0.015), WOOD_FLAT_T, (186, 174, 158))


build_window(*WIN_SM, -1.16, X_E_A, mullions=((-4.02,)))
build_window(*WIN_LG, -1.16, X_E_A, mullions=((-6.47,)))
build_window(*WIN_RANCH, -3.84, X_E_B, mullions=((1.05, 2.02, 3.00)))

# Interior face for the window AC unit protruding slightly inside WIN_RANCH (aged cream louvered face)
frames.mesh.box((X_E_B - 0.14, AC_Y0, AC_Z0), (X_E_B + 0.16, AC_Y1, AC_Z1), PAINT_T, (172, 166, 150), solid=True)
frames.mesh.face([(X_E_B + 0.163, AC_Y0 + 0.02, AC_Z0 + 0.02), (X_E_B + 0.163, AC_Y1 - 0.02, AC_Z0 + 0.02),
                  (X_E_B + 0.163, AC_Y1 - 0.02, AC_Z1 - 0.02), (X_E_B + 0.163, AC_Y0 + 0.02, AC_Z1 - 0.02)],
                 (1, 0, 0), AC_T, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])

# Door frame & transom filling exact difference between painted door (-2.38..-1.10, -1.883..0.935) and 'worn' door
frames.mesh.box((-1.23, DOOR_RAW[0], -1.88), (X_E_A - 0.02, DOOR_Y0, DOOR_RAW[2] + 0.01), WOOD_FLAT_T, (162, 148, 134), solid=True)
frames.mesh.box((-1.23, DOOR_Y1, -1.88), (X_E_A - 0.02, DOOR_RAW[1], DOOR_RAW[2] + 0.01), WOOD_FLAT_T, (162, 148, 134), solid=True)
frames.mesh.box((-1.23, DOOR_Y0, DOOR_HEAD), (X_E_A - 0.02, DOOR_Y1, DOOR_RAW[2] + 0.01), WOOD_FLAT_T, (162, 148, 134), solid=True)
# Plain interior wood architrave around front door
frames.mesh.box((X_E_A, DOOR_Y0 - 0.07, F), (X_E_A + 0.025, DOOR_Y0, DOOR_HEAD + 0.07), PAINT_T, (134, 118, 102))
frames.mesh.box((X_E_A, DOOR_Y1, F), (X_E_A + 0.025, DOOR_Y1 + 0.07, DOOR_HEAD + 0.07), PAINT_T, (134, 118, 102))
frames.mesh.box((X_E_A, DOOR_Y0 - 0.07, DOOR_HEAD), (X_E_A + 0.025, DOOR_Y1 + 0.07, DOOR_HEAD + 0.07), PAINT_T, (134, 118, 102))


def drape_panel(x0, y0, z0, x1, y1, z1):
    """Ordinary old faded oatmeal-beige cotton/linen curtain panel (no velvet, no gold fringe)."""
    frames.mesh.box((x0, y0, z0), (x1, y1, z1), CURTAIN_T, (226, 218, 204))


# WIN_LG ordinary old curtains (drawn open so daylight shines in)
drape_panel(X_E_A + 0.01, WIN_LG[0] - 0.16, F + 0.20, X_E_A + 0.12, WIN_LG[0] + 0.08, WIN_LG[3] + 0.12)
drape_panel(X_E_A + 0.01, WIN_LG[1] - 0.08, F + 0.20, X_E_A + 0.12, WIN_LG[1] + 0.16, WIN_LG[3] + 0.12)
frames.mesh.rod((X_E_A + 0.08, WIN_LG[0] - 0.20, WIN_LG[3] + 0.12), (X_E_A + 0.08, WIN_LG[1] + 0.20, WIN_LG[3] + 0.12), 0.016, STEEL, IRON, sides=8)
drape_panel(X_E_A + 0.01, WIN_LG[0] - 0.14, WIN_LG[3] - 0.04, X_E_A + 0.13, WIN_LG[1] + 0.14, WIN_LG[3] + 0.13)

# WIN_RANCH ordinary old curtains framing the wide front window
drape_panel(X_E_B + 0.01, WIN_RANCH[0] - 0.15, WIN_RANCH[2] - 0.30, X_E_B + 0.12, WIN_RANCH[0] + 0.04, WIN_RANCH[3] + 0.08)
drape_panel(X_E_B + 0.01, WIN_RANCH[1] - 0.04, WIN_RANCH[2] - 0.30, X_E_B + 0.12, WIN_RANCH[1] + 0.15, WIN_RANCH[3] + 0.08)
frames.mesh.rod((X_E_B + 0.08, WIN_RANCH[0] - 0.18, WIN_RANCH[3] + 0.08), (X_E_B + 0.08, WIN_RANCH[1] + 0.18, WIN_RANCH[3] + 0.08), 0.016, STEEL, IRON, sides=8)

# WIN_SM simple matching valance
drape_panel(X_E_A + 0.01, WIN_SM[0] - 0.06, WIN_SM[3] - 0.03, X_E_A + 0.11, WIN_SM[1] + 0.06, WIN_SM[3] + 0.12)

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging front door ('worn' = painted wood door with peeling paint, 0.95 x 2.10 m)
front_door = p.door('worn', (-1.14, DOOR_Y0, F), 90)

# Small muted brass house number plaque outside beside the front door
_nv = np.array([
    [-0.025, -0.14, 1.48], [-0.025, 0.14, 1.48], [-0.025, 0.14, 1.62], [-0.025, -0.14, 1.62],
    [0.005, -0.14, 1.48], [0.005, 0.14, 1.48], [0.005, 0.14, 1.62], [0.005, -0.14, 1.62],
], float)
_nt = np.array([[0, 3, 2], [0, 2, 1], [4, 5, 6], [4, 6, 7], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
_nmat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_nuv = np.array([[1, 1], [0, 1], [0, 0], [1, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_nn = np.array([[-1, 0, 0]] * 4 + [[1, 0, 0]] * 4, float)
_nd = np.full((8, 4), 255, np.uint8)
_nmats = [dff.material(NUM_T, (255, 255, 255, 255), (1.0, 0.0, 1.0)), dff.material(PAINT_T, (*WALNUT, 255), (1.0, 0.0, 1.0))]
p.wall_sign([dff.Part(_nv, _nt, _nmat, _nmats, _nuv, _nn, _nd, _nd)], (-1.23, -2.56, F))

# ---------------------------------------------------------------------------------------------------- cut shabbyhouse01_lvs (own model + Swap=)
vis_holes = [
    ((-1.25, DOOR_RAW[0], -1.878), (X_E_A + 0.02, DOOR_RAW[1], DOOR_RAW[2])),
    ((-1.25, WIN_SM[0], WIN_SM[2]), (X_E_A + 0.02, WIN_SM[1], WIN_SM[3])),
    ((-1.25, WIN_LG[0], WIN_LG[2]), (X_E_A + 0.02, WIN_LG[1], WIN_LG[3])),
    ((-3.94, WIN_RANCH[0], WIN_RANCH[2]), (X_E_B + 0.02, WIN_RANCH[1], WIN_RANCH[3])),
]
col_holes = [
    ((-1.40, DOOR_RAW[0], -1.92), (X_E_A + 0.02, DOOR_RAW[1], DOOR_RAW[2] + 0.02)),
    ((-1.40, WIN_SM[0], WIN_SM[2]), (X_E_A + 0.02, WIN_SM[1], WIN_SM[3])),
    ((-1.40, WIN_LG[0], WIN_LG[2]), (X_E_A + 0.02, WIN_LG[1], WIN_LG[3])),
    ((-4.10, WIN_RANCH[0], WIN_RANCH[2]), (X_E_B + 0.02, WIN_RANCH[1], WIN_RANCH[3])),
]
ROOM_A = ((X_E_A - 0.02, Y_N - 0.02, -1.878), (X_W + 0.02, Y_ARCH + 0.02, 1.32))
ROOM_B = ((X_E_B - 0.02, Y_ARCH - 0.02, -1.878), (X_W + 0.02, Y_S + 0.02, 1.32))

parts = []
for q in B.parts:
    for box in (ROOM_A, ROOM_B):
        q = cut.part(q, *box, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Clean stucco reveal frames inside the cut openings
parts.append(cut.frame((-1.227, DOOR_RAW[0], -1.88), (X_E_A, DOOR_RAW[1], DOOR_RAW[2]), 0, 'badhousewall02_256', uv=0.35))
parts.append(cut.frame((-1.227, WIN_SM[0], WIN_SM[2]), (X_E_A, WIN_SM[1], WIN_SM[3]), 0, 'badhousewall02_256', uv=0.35))
parts.append(cut.frame((-1.227, WIN_LG[0], WIN_LG[2]), (X_E_A, WIN_LG[1], WIN_LG[3]), 0, 'badhousewall02_256', uv=0.35))
parts.append(cut.frame((-3.922, WIN_RANCH[0], WIN_RANCH[2]), (X_E_B, WIN_RANCH[1], WIN_RANCH[3]), 0, 'badhousewall02_256', uv=0.35))

solid = B.collision
for box in (ROOM_A, ROOM_B):
    solid = cut.collision(solid, *box, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))

old_num = B.number
new_b = scene.Thing(B.name, B.archive, B.position, B.rows, parts, solid, B.number, B.quaternion)
p.model(new_b, 'ar_magician_bldg')
new_b.outside = True
p.context[p.context.index(B)] = new_b
p.building = new_b
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (old_num, new_b.number, *new_b.position))
B = new_b


# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def floor_lamp(x, y, shade_col, trim_col, height=1.62, seed=0):
    """Ordinary worn bungalow floor lamp with muted shade."""
    s = sets.Set(p, 'floor lamp %d' % seed, (x, y, F), 0, seed)
    lm = s.mesh
    lm.rod((0, 0, 0.0), (0, 0, 0.04), 0.16, STEEL, IRON, sides=10)
    lm.rod((0, 0, 0.04), (0, 0, 0.09), 0.09, WOOD_FLAT_T, (152, 134, 118), sides=8)
    lm.rod((0, 0, 0.09), (0, 0, height - 0.18), 0.017, STEEL, IRON, sides=8)
    lm.rod((0, 0, height * 0.45), (0, 0, height * 0.49), 0.038, STEEL, BRASS, sides=8)
    sz = height - 0.30
    lm.rod((0, 0, sz), (0, 0, sz + 0.28), 0.21, PAINT_T, shade_col, sides=10, end_radius=0.12)
    lm.rod((0, 0, sz - 0.025), (0, 0, sz), 0.212, PAINT_T, trim_col, sides=10, end_radius=0.21)
    lm.rod((0, 0, sz + 0.02), (0, 0, sz + 0.06), 0.06, PAINT_T, (240, 228, 200), sides=8)
    lm.solid((-0.17, -0.17, 0), (0.17, 0.17, height))
    s.occupies((-0.19, -0.19, 0), (0.19, 0.19, height))
    lm.make()


def table_lamp(x, y, z, shade_col, trim_col, base_col=(112, 96, 82), seed=0):
    """Ordinary worn parlor table lamp (rests on already-occupied furniture)."""
    s = sets.Set(p, 'table lamp %d' % seed, (x, y, z), 0, seed)
    lm = s.mesh
    lm.rod((0, 0, 0.0), (0, 0, 0.04), 0.08, STEEL, IRON, sides=8)
    lm.rod((0, 0, 0.04), (0, 0, 0.24), 0.048, PAINT_T, base_col, sides=8, end_radius=0.028)
    lm.rod((0, 0, 0.24), (0, 0, 0.32), 0.014, STEEL, BRASS, sides=6)
    lm.rod((0, 0, 0.28), (0, 0, 0.45), 0.15, PAINT_T, shade_col, sides=10, end_radius=0.085)
    lm.rod((0, 0, 0.258), (0, 0, 0.28), 0.152, PAINT_T, trim_col, sides=10, end_radius=0.15)
    lm.make()


def top_hat(mesh, cx, cy, z, band_col=(44, 28, 28)):
    """One worn black silk top hat (brim 32 cm wide, crown 16 cm high)."""
    FELT_BLK = (10, 9, 11)
    mesh.rod((cx, cy, z), (cx, cy, z + 0.014), 0.16, PAINT_T, FELT_BLK, sides=10)
    mesh.rod((cx, cy, z + 0.014), (cx, cy, z + 0.045), 0.105, PAINT_T, band_col, sides=10)
    mesh.rod((cx, cy, z + 0.045), (cx, cy, z + 0.175), 0.103, PAINT_T, FELT_BLK, sides=10, end_radius=0.11)


# ---------------------------------------------------------------------------------------------------- Wing A: Entry & Lounge
# Faded vintage rug under sofa & coffee table + plain dark entry mat inside front door (no trapdoor, no stray card!)
rugs = sets.Set(p, 'rugs', (0, 0, 0), 270, 10)
rugs.mesh.face([(0.55, -6.55, F + 0.006), (2.72, -6.55, F + 0.006), (2.72, -3.95, F + 0.006), (0.55, -3.95, F + 0.006)],
               (0, 0, 1), RUG_T, colour=(228, 222, 214), fit=True)
rugs.mesh.face([(-0.98, DOOR_C - 0.50, F + 0.005), (-0.18, DOOR_C - 0.50, F + 0.005),
                (-0.18, DOOR_C + 0.50, F + 0.005), (-0.98, DOOR_C + 0.50, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
rugs.mesh.make()

# Tired chevron sofa (1756 low_couch_4, front at -y) facing west toward TV credenza
SOFA_AT = (0.88, -5.25)
prop(1756, SOFA_AT[0], SOFA_AT[1], 0)

# Vintage wooden TV credenza against west wall (x=2.76..3.25, y=-5.95..-4.55)
tv_cab = sets.Set(p, 'tv credenza', (X_W, -5.25, F), 180, 12)
tm = tv_cab.mesh
tm.box((-0.72, -0.49, 0.08), (0.72, -0.02, 0.56), WOOD_FLAT_T, (186, 168, 148))
tm.box((-0.75, -0.51, 0.56), (0.75, -0.01, 0.60), WOOD_FLAT_T, (198, 178, 158))
for lx in (-0.66, 0.62):
    for ly in (-0.44, -0.08):
        tm.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.08), PAINT_T, DARK)
for dx in (-0.34, 0.34):
    tm.box((dx - 0.28, -0.50, 0.14), (dx + 0.28, -0.48, 0.50), WOOD_T, (170, 154, 138))
    tm.box((dx - 0.05, -0.515, 0.31), (dx + 0.05, -0.495, 0.335), STEEL, BRASS)
# Stack of VHS tapes beside the TV (muted 1992 spine colours)
for i, col in enumerate(((56, 58, 66), (92, 62, 58), (64, 74, 62))):
    tm.box((0.44, -0.34, 0.60 + i * 0.032), (0.66, -0.18, 0.628 + i * 0.032), PAINT_T, col)
# Rabbit-ear antenna resting atop the CRT TV
tm.rod((-0.08, -0.24, 1.31), (-0.08, -0.24, 1.35), 0.06, PAINT_T, DARK, sides=8)
tm.rod((-0.08, -0.24, 1.34), (-0.42, -0.26, 1.76), 0.008, STEEL, (186, 188, 190), sides=6)
tm.rod((-0.08, -0.24, 1.34), (0.26, -0.22, 1.76), 0.008, STEEL, (186, 188, 190), sides=6)
tm.solid((-0.75, -0.51, 0), (0.75, 0, 0.60))
tv_cab.occupies((-0.75, -0.51, 0), (0.75, 0, 1.35))
tm.make()
# Classic chunky CRT TV (1786 swank_tv_4, screen at -y -> facing 180 points -x east toward sofa)
prop(1786, X_W - 0.28, -5.32, 180, z=F + 0.60, collide=False)

# Low worn coffee table in front of sofa
coffee = sets.Set(p, 'coffee table', (2.30, -5.25, F), 0, 14)
cfm = coffee.mesh
cfm.box((-0.52, -0.21, 0.36), (0.52, 0.21, 0.41), WOOD_FLAT_T, (188, 170, 150))
for lx in (-0.46, 0.40):
    for ly in (-0.17, 0.12):
        cfm.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.36), WOOD_FLAT_T, (156, 138, 120))
# Fanned deck of cards & old worn magazine on coffee table
for i in range(4):
    cfm.box((-0.24 + i * 0.025, -0.09 + i * 0.012, 0.41 + i * 0.002), (-0.17 + i * 0.025, 0.01 + i * 0.012, 0.413 + i * 0.002),
            PAINT_T, (218, 212, 196))
cfm.box((0.06, -0.13, 0.41), (0.32, 0.09, 0.425), PAINT_T, (132, 102, 86))
cfm.solid((-0.52, -0.21, 0), (0.52, 0.21, 0.41))
coffee.occupies((-0.52, -0.21, 0), (0.52, 0.21, 0.52))
cfm.make()
sets.cup(p, (2.34, -4.90, F + 0.41), 40, (218, 210, 196), mug=True, seed=15)

# Quiet tarnished-brass doves' cage on a plain wooden pedestal beside WIN_LG
cage = sets.Set(p, 'doves cage', (-0.54, -6.58, F), 0, 16)
cg = cage.mesh
cg.rod((0, 0, 0.0), (0, 0, 0.05), 0.24, WOOD_FLAT_T, (162, 146, 128), sides=10)
cg.rod((0, 0, 0.05), (0, 0, 0.88), 0.042, WOOD_FLAT_T, (172, 154, 136), sides=8)
cg.rod((0, 0, 0.88), (0, 0, 0.93), 0.26, WOOD_FLAT_T, (182, 164, 146), sides=10)
cg.rod((0, 0, 0.93), (0, 0, 0.98), 0.25, STEEL, BRASS, sides=10)
cg.rod((0, 0, 1.38), (0, 0, 1.41), 0.255, STEEL, BRASS, sides=10)
cg.rod((0, 0, 1.59), (0, 0, 1.62), 0.11, STEEL, BRASS, sides=10)
cg.rod((0, 0, 1.62), (0, 0, 1.69), 0.015, STEEL, BRASS, sides=6)
for i in range(10):
    a = i * 2 * math.pi / 10
    bx, by = 0.24 * math.cos(a), 0.24 * math.sin(a)
    tx, ty = 0.10 * math.cos(a), 0.10 * math.sin(a)
    cg.rod((bx, by, 0.98), (bx, by, 1.40), 0.006, STEEL, BRASS, sides=5)
    cg.rod((bx, by, 1.40), (tx, ty, 1.60), 0.006, STEEL, BRASS, sides=5)
cg.rod((-0.22, 0.0, 1.15), (0.22, 0.0, 1.15), 0.012, WOOD_FLAT_T, (188, 168, 142), sides=6)
for dx, col in ((-0.07, (226, 222, 214)), (0.07, (218, 214, 204))):
    cg.rod((dx, -0.02, 1.19), (dx, 0.03, 1.26), 0.042, PAINT_T, col, sides=8, end_radius=0.032)
    cg.rod((dx, 0.02, 1.26), (dx, 0.04, 1.31), 0.026, PAINT_T, col, sides=8)
    cg.rod((dx, 0.045, 1.28), (dx, 0.075, 1.275), 0.008, PAINT_T, (176, 134, 82), sides=5)
cg.solid((-0.26, -0.26, 0), (0.26, 0.26, 1.66))
cage.occupies((-0.28, -0.28, 0), (0.28, 0.28, 1.72))
cg.make()

# Tall worn open-front wooden bookshelf against north wall (y=-7.72, x=1.50..3.00)
shelf = sets.Set(p, 'bookshelf', (2.22, Y_N, F), 90, 18)
bm = shelf.mesh
bm.box((-0.76, -0.06, 0.0), (0.76, -0.01, 1.98), WOOD_FLAT_T, (146, 128, 110))
bm.box((-0.76, -0.36, 0.0), (-0.70, -0.02, 1.98), WOOD_FLAT_T, (166, 148, 130))
bm.box((0.70, -0.36, 0.0), (0.76, -0.02, 1.98), WOOD_FLAT_T, (166, 148, 130))
bm.box((-0.80, -0.38, 1.96), (0.80, -0.01, 2.02), WOOD_FLAT_T, (152, 134, 118))
for sz in (0.14, 0.56, 0.98, 1.40, 1.80):
    bm.box((-0.72, -0.36, sz), (0.72, -0.04, sz + 0.03), WOOD_FLAT_T, (182, 162, 142))
# Calm, worn old books in realistic muted bindings
book_cols = ((78, 46, 40), (46, 56, 68), (104, 86, 62), (56, 48, 44), (52, 66, 54), (86, 60, 44))
for row_i, sz in enumerate((0.17, 0.59, 1.01, 1.43)):
    bx = -0.66
    for j in range(13):
        bw = 0.052 + ((j * 13 + row_i * 7) % 3) * 0.014
        bh = 0.25 + ((j * 17 + row_i * 5) % 4) * 0.032
        bm.box((bx, -0.31, sz), (bx + bw, -0.08, sz + bh), PAINT_T, book_cols[(j + row_i) % len(book_cols)])
        bx += bw + 0.022
        if bx > 0.58:
            break
# Plain faded cardboard storage box on top (no bright pink hatbox)
bm.box((-0.52, -0.32, 2.02), (-0.18, -0.08, 2.24), PAINT_T, (118, 96, 72))
bm.box((-0.53, -0.33, 2.22), (-0.17, -0.07, 2.27), PAINT_T, (132, 108, 82))
bm.solid((-0.80, -0.38, 0), (0.80, 0, 2.02))
shelf.occupies((-0.80, -0.38, 0), (0.80, 0, 2.32))
bm.make()

# Low worn wooden sideboard under WIN_SM on east wall
side_a = sets.Set(p, 'east sideboard', (X_E_A, -4.02, F), 0, 20)
sa = side_a.mesh
sa.box((-0.70, -0.40, 0.08), (0.70, -0.02, 0.78), WOOD_FLAT_T, (176, 158, 138))
sa.box((-0.73, -0.43, 0.78), (0.73, -0.01, 0.82), WOOD_FLAT_T, (192, 174, 154))
for lx in (-0.64, 0.60):
    for ly in (-0.36, -0.07):
        sa.box((lx, ly, 0.0), (lx + 0.045, ly + 0.045, 0.08), PAINT_T, DARK)
for dx in (-0.36, 0.36):
    sa.box((dx - 0.28, -0.41, 0.14), (dx + 0.28, -0.39, 0.72), WOOD_T, (164, 148, 132))
    sa.box((dx - 0.02, -0.425, 0.40), (dx + 0.02, -0.405, 0.46), STEEL, BRASS)
# Old silent 1992 wooden tabletop radio
sa.box((-0.42, -0.28, 0.82), (-0.08, -0.10, 0.99), WOOD_FLAT_T, (148, 126, 106))
sa.box((-0.39, -0.29, 0.85), (-0.18, -0.27, 0.96), PAINT_T, (72, 64, 56))
sa.box((-0.16, -0.29, 0.91), (-0.10, -0.27, 0.96), PAINT_T, (196, 184, 154))
sa.solid((-0.73, -0.43, 0), (0.73, 0, 0.82))
side_a.occupies((-0.73, -0.43, 0), (0.73, 0, 1.32))
sa.make()

# Plain wooden coat rack with ordinary dark overcoat (north of front door swing -> clear!)
rack = sets.Set(p, 'coat rack', (-0.70, -2.76, F), 0, 22)
rk = rack.mesh
rk.rod((0, 0, 0.0), (0, 0, 0.05), 0.19, WOOD_FLAT_T, (152, 134, 116), sides=8)
rk.rod((0, 0, 0.05), (0, 0, 1.72), 0.028, WOOD_FLAT_T, (162, 144, 126), sides=8)
rk.rod((0.02, -0.02, 0.62), (0.02, -0.02, 1.48), 0.16, PAINT_T, (30, 27, 25), sides=8, end_radius=0.072)
rk.solid((-0.20, -0.20, 0), (0.20, 0.20, 1.85))
rack.occupies((-0.22, -0.22, 0), (0.22, 0.22, 1.90))
rk.make()

# Mismatched plaid armchair (1765 low_single_2, front -y) facing north-west toward coffee table & lounge
prop(1765, 2.55, -2.45, 220)

# Ordinary muted lamps in Wing A (aged oatmeal/parchment shades, plain brown trim)
floor_lamp(0.65, -3.48, (172, 158, 132), (108, 92, 72), height=1.60, seed=24)
table_lamp(X_E_A + 0.24, -3.65, F + 0.82, (164, 154, 132), (102, 88, 70), base_col=(68, 56, 44), seed=25)

# ---------------------------------------------------------------------------------------------------- Wing B: Back Room
# Plain worn low wooden platform along west wall (exact same footprint as before, no gold nosing, no backdrop curtain)
riser = sets.Set(p, 'wood platform', (0, 0, 0), 270, 30)
rm = riser.mesh
rm.box((1.88, 0.15, F), (X_W, 4.05, F + 0.10), FLOOR_T, (194, 180, 162))
rm.solid((1.88, 0.15, F), (X_W, 4.05, F + 0.10))
riser.occupies((1.88, 0.15, F), (X_W, 4.05, F + 0.11))
rm.make()

# Worn brown leather-and-wood stage trunk on the platform (one of the few clues to his past, holding THE top hat!)
trunk = sets.Set(p, 'stage trunk', (2.54, 1.15, F + 0.10), 172, 32)
tr = trunk.mesh
tr.box((-0.54, -0.30, 0.0), (0.54, 0.30, 0.50), TRUNK_T, (255, 255, 255), fit=True)
# Dull tarnished brass corner guards & straps
for cx in (-0.55, 0.51):
    for cy in (-0.31, 0.27):
        tr.box((cx, cy, 0.0), (cx + 0.045, cy + 0.045, 0.51), STEEL, BRASS)
# Slightly propped lid showing faded dark cloth lining, coiled rope & THE one black silk top hat
tr.box((-0.54, -0.30, 0.50), (0.54, 0.30, 0.56), PAINT_T, (56, 38, 34))
tr.box((-0.55, 0.04, 0.52), (0.55, 0.32, 0.68), PAINT_T, (48, 36, 30))
tr.box((-0.55, 0.04, 0.52), (0.55, 0.07, 0.68), STEEL, BRASS)
top_hat(tr, -0.18, -0.06, 0.56, band_col=(48, 32, 32))
tr.rod((0.24, -0.04, 0.58), (0.24, -0.04, 0.62), 0.12, PAINT_T, (138, 120, 92), sides=10)
tr.solid((-0.55, -0.31, 0), (0.55, 0.31, 0.66))
trunk.occupies((-0.57, -0.33, 0), (0.57, 0.33, 0.78))
tr.make()

# Ordinary worn wooden storage cupboard / armoire replacing the purple sword cabinet (same footprint & collision!)
cab = sets.Set(p, 'storage cupboard', (2.56, 2.95, F + 0.10), 180, 34)
cm = cab.mesh
# Plinth & plain brown wood carcass
cm.box((-0.42, -0.34, 0.0), (0.42, 0.34, 0.10), WOOD_FLAT_T, (138, 122, 106))
cm.box((-0.40, -0.32, 0.10), (0.40, 0.32, 1.82), WOOD_FLAT_T, (162, 144, 126))
cm.box((-0.44, -0.36, 1.82), (0.44, 0.36, 1.90), WOOD_FLAT_T, (148, 130, 114))
# Two plain panelled wood doors & small dull brass knobs
for dx in (-0.20, 0.20):
    cm.box((dx - 0.18, -0.34, 0.16), (dx + 0.18, -0.31, 1.76), WOOD_T, (174, 156, 138))
cm.box((-0.05, -0.365, 0.96), (-0.02, -0.33, 1.04), STEEL, BRASS)
cm.box((0.02, -0.365, 0.96), (0.05, -0.33, 1.04), STEEL, BRASS)
# Plain faded cardboard storage box resting quietly on top
cm.box((-0.28, -0.22, 1.90), (0.14, 0.14, 2.12), PAINT_T, (122, 100, 74))
cm.box((-0.29, -0.23, 2.10), (0.15, 0.15, 2.15), PAINT_T, (134, 110, 82))
cm.solid((-0.44, -0.38, 0), (0.44, 0.36, 1.90))
cab.occupies((-0.48, -0.40, 0), (0.48, 0.38, 2.16))
cm.make()

# Plain card practice table under the ranch window with muted olive-grey baize cloth
TABLE_X, TABLE_Y = -2.25, 2.05
tbl = sets.Set(p, 'card table', (TABLE_X, TABLE_Y, F), 0, 36)
ct = tbl.mesh
ct.box((-0.41, -0.41, 0.69), (0.41, 0.41, 0.74), WOOD_FLAT_T, (168, 150, 132))
ct.box((-0.36, -0.36, 0.74), (0.36, 0.36, 0.748), FELT_T, (255, 255, 255))
for lx in (-0.37, 0.32):
    for ly in (-0.37, 0.32):
        ct.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.69), WOOD_FLAT_T, (148, 130, 114))
# Quiet small props: fanned deck of cards, plain wand & dull brass rings (no extra hat)
ct.rod((-0.02, -0.22, 0.758), (0.24, -0.05, 0.758), 0.009, PAINT_T, (32, 28, 28), sides=6)
ct.rod((-0.02, -0.22, 0.758), (0.03, -0.188, 0.758), 0.010, PAINT_T, (218, 212, 198), sides=6)
ct.rod((0.19, -0.082, 0.758), (0.24, -0.05, 0.758), 0.010, PAINT_T, (218, 212, 198), sides=6)
for rx, ry in ((0.14, 0.14), (0.20, 0.18)):
    ct.rod((rx, ry, 0.748), (rx, ry, 0.762), 0.062, STEEL, BRASS, sides=10)
for i in range(5):
    ct.box((-0.26 + i * 0.03, -0.20 + i * 0.014, 0.749 + i * 0.002),
           (-0.19 + i * 0.03, -0.10 + i * 0.014, 0.752 + i * 0.002), PAINT_T, (220, 214, 198))
ct.solid((-0.41, -0.41, 0), (0.41, 0.41, 0.75))
tbl.occupies((-0.41, -0.41, 0), (0.41, 0.41, 0.90))
ct.make()

# Two mismatched chairs facing the card table (exact same spots & facings)
prop(1720, TABLE_X, TABLE_Y + 0.88, 270)
prop(1811, TABLE_X, TABLE_Y - 0.92, 180)

# Plain worn wooden sideboard along south wall (holding muted wooden box & dark glass bottles, no extra hat)
side_b = sets.Set(p, 'prop sideboard', (0.05, Y_S, F), 270, 38)
sb = side_b.mesh
sb.box((-0.92, -0.40, 0.08), (0.92, -0.02, 0.86), WOOD_FLAT_T, (166, 148, 130))
sb.box((-0.95, -0.43, 0.86), (0.95, -0.01, 0.90), WOOD_FLAT_T, (184, 166, 148))
for lx in (-0.86, 0.82):
    for ly in (-0.36, -0.08):
        sb.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.08), PAINT_T, DARK)
for dx in (-0.54, 0.0, 0.54):
    sb.box((dx - 0.24, -0.41, 0.14), (dx + 0.24, -0.39, 0.80), WOOD_T, (156, 140, 124))
    sb.box((dx - 0.04, -0.425, 0.46), (dx + 0.04, -0.405, 0.485), STEEL, BRASS)
# Plain wooden keepsake box & two muted dark amber/olive bottles
sb.box((-0.34, -0.32, 0.90), (0.04, -0.10, 1.05), WOOD_FLAT_T, (142, 116, 92))
sb.box((-0.35, -0.33, 1.03), (0.05, -0.09, 1.06), WOOD_FLAT_T, (156, 130, 104))
for cx, ch, col in ((0.30, 0.22, (48, 60, 42)), (0.42, 0.18, (72, 50, 34))):
    sb.rod((cx, -0.22, 0.90), (cx, -0.22, 0.90 + ch), 0.036, PAINT_T, col, sides=8)
    sb.rod((cx, -0.22, 0.90 + ch), (cx, -0.22, 0.90 + ch + 0.05), 0.016, PAINT_T, col, sides=6)
sb.solid((-0.95, -0.43, 0), (0.95, 0, 0.90))
side_b.occupies((-0.95, -0.43, 0), (0.95, 0, 1.38))
sb.make()

# Ordinary muted lamps in Wing B
floor_lamp(2.68, -0.18, (168, 154, 126), (104, 88, 68), height=1.68, seed=40)
table_lamp(0.68, Y_S - 0.22, F + 0.90, (172, 160, 136), (108, 94, 74), base_col=(74, 62, 48), seed=41)

# Plain worn brown stool in the south-east corner under the ranch window
stool = sets.Set(p, 'magic stool', (-3.22, 3.85, F), 0, 42)
stl = stool.mesh
stl.rod((0, 0, 0.42), (0, 0, 0.48), 0.19, PAINT_T, (56, 40, 28), sides=10)
stl.rod((0, 0, 0.41), (0, 0, 0.43), 0.195, STEEL, IRON, sides=10)
for i in range(4):
    a = i * math.pi / 2 + math.pi / 4
    stl.rod((0.12 * math.cos(a), 0.12 * math.sin(a), 0.0), (0.09 * math.cos(a), 0.09 * math.sin(a), 0.42), 0.018, WOOD_FLAT_T, (148, 130, 114), sides=6)
stl.solid((-0.20, -0.20, 0), (0.20, 0.20, 0.48))
stool.occupies((-0.22, -0.22, 0), (0.22, 0.22, 0.56))
stl.make()

# ---------------------------------------------------------------------------------------------------- 3 framed posters & calendar
def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'poster ' + name, (x, y, F), facing, 50)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.025, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=0.95)
    s.mesh.box((-width / 2 - 0.03, -0.022, z - F - height / 2 - 0.03),
               (width / 2 + 0.03, -0.002, z - F + height / 2 + 0.03), WOOD_FLAT_T, (124, 102, 82))
    s.mesh.make()


# Just three faded framed posters across the bungalow + the September 1992 calendar
hang(X_W - 0.006, -3.55, F + 1.82, 180, POSTER1, 0.64, 0.90, 'mervin', tilt=-1.0)
hang(X_W - 0.006, 1.15, F + 1.82, 180, POSTER2, 0.56, 0.80, 'doves')
hang(-2.05, Y_S - 0.006, F + 1.82, 270, POSTER3, 0.64, 0.90, 'farewell', tilt=1.0)
hang(X_E_A + 0.006, -3.05, F + 1.72, 0, CAL_T, 0.46, 0.46, 'calendar')

# Plain flush frosted-glass ceiling dome lamps (classic 1950s bungalow fixture)
sets.ceiling_lamps(p, (1.10, -4.40, F), 270, H - F, rows=1, columns=2, spacing=(2.2, 2.8), style='dome', colour=(242, 228, 198))
sets.ceiling_lamps(p, (-0.15, 2.05, F), 270, H - F, rows=1, columns=2, spacing=(2.8, 2.0), style='dome', colour=(238, 224, 194))

# ---------------------------------------------------------------------------------------------------- people (life.Home - 3 locals)
# Mervin lives here, watches the doves, practices sleight-of-hand & naps before the TV.
# Two visitors (his sister/friend Clara and a young apprentice) come and go through the front door!
h = life.Home(p)
h.point('street', -2.65, DOOR_C, F)
h.point('hall', 0.15, DOOR_C, F)
h.point('lounge_mid', 1.65, -3.35, F)
h.point('lounge_front', 1.68, -4.25, F)
h.point('doves', -0.05, -5.85, F)
h.point('arch', 0.85, -0.45, F)
h.point('rehearsal', 0.55, 1.05, F)
h.point('stage_front', 1.45, 2.05, F)
h.point('card_north', TABLE_X + 0.70, TABLE_Y + 0.87, F)
h.point('card_south', TABLE_X + 0.90, TABLE_Y - 0.71, F)

h.link('street', 'hall', 'lounge_mid', 'lounge_front')
h.link('lounge_mid', 'arch', 'rehearsal', 'stage_front')
h.link('rehearsal', 'card_north')
h.link('rehearsal', 'card_south')
h.link('hall', 'doves')

# Spots (matching seat heights measured above: 1756=0.484 -> up=-0.02, 1720=0.504 -> up=0.13)
h.spot('sofa', 'lounge_front', (0.88, -5.25), (1, 0), 'lounge', F, up=-0.02)
h.spot('cards_n', 'card_north', (TABLE_X, TABLE_Y + 0.88), (0, -1), 'at_table', F, up=0.13)
h.spot('cards_s', 'card_south', (TABLE_X, TABLE_Y - 0.92), (0, 1), 'at_table', F, up=0.13)
h.spot('watch_doves', 'doves', (-0.05, -6.15), (-1, -0.6), 'look', F)
h.spot('cupboard', 'stage_front', (1.45, 2.85), (1, 0.1), 'look', F)
h.spot('trunk', 'stage_front', (1.45, 1.25), (1, -0.1), 'stand', F)

# Away point on flat carport driveway apron out of sight behind shabbyhouse02_lvs
h.away(-6.5, -11.8, -1.95)
h.away_during('HEIST4')

# 3 people with varied daily schedules
h.person(158, 'man', {7: 'watch_doves', 9: 'cards_n', 13: 'out', 17: 'sofa', 21: 'cupboard'})   # Mervin (retired magician)
h.person(198, 'woman', {0: 'out', 10: 'cards_s', 12: 'trunk', 15: 'out'})                       # Clara (sister/neighbor)
h.person(170, 'man', {0: 'out', 16: 'cupboard', 18: 'cards_n', 20: 'out'})                      # Apprentice (late afternoon)

ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X_E_B, Y_N, F - 0.2), *local(X_W, Y_S, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.MagicianLV]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

# ---------------------------------------------------------------------------------------------------- openings, street & goals
p.street = local(-5.2, DOOR_C, F + 0.4)
p.opening((-1.23, DOOR_Y0 + 0.035, F), (X_E_A, DOOR_Y1 - 0.035, DOOR_HEAD - 0.035), axis=0)
p.opening((-1.23, WIN_SM[0], WIN_SM[2]), (X_E_A, WIN_SM[1], WIN_SM[3]), axis=0)
p.opening((-1.23, WIN_LG[0], WIN_LG[2]), (X_E_A, WIN_LG[1], WIN_LG[3]), axis=0)
p.opening((-3.92, WIN_RANCH[0], WIN_RANCH[2]), (X_E_B, WIN_RANCH[1], WIN_RANCH[3]), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (0.15, DOOR_C),
    'archway': (0.85, -0.45),
    'lounge sofa': (1.68, -4.25),
    'tv credenza': (2.55, -4.25),
    'doves cage': (-0.05, -5.95),
    'bookshelf': (2.22, -6.95),
    'east sideboard': (-0.18, -4.02),
    'rehearsal center': (0.55, 2.05),
    'stage trunk': (1.45, 1.15),
    'storage cupboard': (1.45, 2.95),
    'card table': (TABLE_X + 0.90, TABLE_Y),
    'prop sideboard': (0.05, 3.60),
}.items()}

EYES = [local(*q) for q in (
    (0.15, DOOR_C, F + 1.65),
    (1.45, -3.10, F + 1.65),
    (0.05, -5.65, F + 1.65),
    (2.35, -3.65, F + 1.65),
    (2.10, -6.70, F + 1.65),
    (0.85, -0.45, F + 1.65),
    (0.55, 1.85, F + 1.65),
    (-1.05, 2.05, F + 1.65),
    (-2.95, 3.25, F + 1.65),
    (1.35, 3.45, F + 1.65),
    (1.25, 0.55, F + 1.65),
    (-0.20, 3.35, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=74, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-18.5, -2.5, 0.4), (-1.2, -1.5, -0.3), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-0.25, -1.55, 17.5), (-0.25, -1.52, F), (1280, 800), 54, cut=B.position[2] + 0.95)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-0.65, -1.65, F + 1.62), (2.25, -4.95, F + 0.95), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-1.35, 0.25, F + 1.65), (2.25, 2.55, F + 0.92), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    lounge = look((2.55, -7.10, F + 1.65), (0.05, -4.45, F + 0.90), (1280, 800), 80)
    lounge.save(os.path.join(folder, 'lounge.png'))
    stage = look((1.75, 3.95, F + 1.60), (-2.15, 1.85, F + 0.85), (1280, 800), 80)
    stage.save(os.path.join(folder, 'stage.png'))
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
