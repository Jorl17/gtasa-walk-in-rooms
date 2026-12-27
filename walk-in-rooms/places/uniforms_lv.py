"""Silver Star Uniforms in Las Venturas: the west ground-floor unit of vgnlowbuild17 (next to the drive-through bomb shop).

A 1992 back-of-house uniform store and tailoring room for casino staff. Raw grey concrete floor, cinder-block walls,
concrete ceiling ribs with exposed ducting and bright twin fluorescent tubes. Dealers enter through the real aluminum-framed
glass double doors into a concrete lobby with shift lockers, a bow-tie pegboard display, a fitting mirror, and a steel-shuttered
collection hatch. Behind the hatch wait four endless parallel rolling rails plus a long back wall rail packed with waistcoats,
tuxedo shirts, and sequined show jackets, a 4 m long cutting table with fabric bolts, patterns, shears, and a cast-iron sewing
machine, two steam-iron pressing stations with a wheeled garment steamer, and a row of staff lockers with the shift roster.

The east bay (the bomb garage vegaswestbmb02 and its shutter doors vgwbom1/vgwbom2) is left completely untouched.
In the frame of vgnlowbuild17: +x is east, +y is north, +z is up; flat ground/apron is at z = -3.773.
"""
import math
import os
import random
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

p = Place('UniformsLV', 'vgnlowbuild17', (2002, 2311), 102340, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# ---------------------------------------------------------------------------------------------------- geometry constants
GROUND = -3.773                     # flat vegasnland12/13 & apron level under west bay
F = -3.71                           # room floor: +6.3 cm above ground (> 4 cm everywhere)
C = -0.11                           # concrete ceiling: 3.60 m interior height (well below roof col box at +1.038)
X0, X1 = -8.38, -0.50               # inner faces of west and east walls (7.88 m wide; >2.0 m clear of bomb garage blob2 at world x=2002.96)
Y0, Y1 = -12.15, 1.35               # inner faces of south storefront wall and north back wall (13.50 m deep)
OUT_S = -12.53                      # outer south wall face of vgnlowbuild17

# Existing recessed storefront opening (corporate3green_128): x = -5.27..-0.63, y = -12.15, z = -3.77..-0.80
SF_X0, SF_X1 = -5.27, -0.63
SF_TOP = -0.80
DOOR_Y = -12.155                    # flush with corporate3green_128 plane (-12.15) so door & sidelights match outer wall
DOOR_TOP = F + 2.10                 # matches shop_narrow height (2.10 m)
DOOR_LX = -3.91                     # left hinge (-3.91 -> -2.96)
DOOR_RX = -1.99                     # right hinge (-1.99 -> -2.94); 2 cm center gap

# Hatch partition dividing lobby from tailoring floor
PART_Y = -7.85                      # center of cinder-block partition (thick = 0.24 -> -7.97..-7.73)
PART_X1 = -1.95                     # leaves a 1.45 m open staff doorway on east side (-1.95..-0.50)
STAFF_TOP = F + 2.38                # concrete lintel header over staff doorway
HATCH_X0, HATCH_X1 = -5.85, -3.25   # 2.60 m wide dealer collection hatch
HATCH_Z0, HATCH_Z1 = F + 0.96, F + 2.24

# Palette (muted 1992 Las Venturas concrete back-of-house + rich casino uniform accents)
CONC_COL = (148, 150, 148)
BLOCK_COL = (162, 166, 164)
DARK_IRON = (52, 56, 60)
LOCKER_GREY = (98, 114, 118)
LOCKER_DARK = (66, 78, 82)
STEEL_COL = (196, 202, 206)
ALUM_COL = (176, 182, 186)
BIRCH_COL = (192, 160, 118)
CREAM = (238, 234, 222)
INK = (34, 38, 42)
CRIMSON = (146, 36, 44)
EMERALD = (34, 104, 72)
GOLD = (206, 164, 62)
NAVY = (36, 52, 86)
MUSTARD = (204, 172, 68)


# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def noise_img(w, h, base, spread, seed, blur=0.6):
    rng = np.random.default_rng(seed)
    a = np.array(base, float) + rng.normal(0, spread, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))


def make_concrete_floor():
    """Realistic weathered poured concrete slab: fine speckle, gentle cloudy tonal wear, and expansion joints."""
    rng = np.random.default_rng(101)
    base = np.full((256, 256, 3), CONC_COL, float)
    # Soft low-frequency cloudy variation (no polka-dot ellipses!)
    cloud = rng.normal(0, 1, (16, 16, 1))
    cloud_im = Image.fromarray(np.clip(cloud[:, :, 0] * 18 + 128, 0, 255).astype(np.uint8)).resize((256, 256), Image.BICUBIC)
    cloud_arr = (np.asarray(cloud_im, float) - 128.0)[:, :, None] * 0.55
    speck = rng.normal(0, 4.5, (256, 256, 1))
    im = Image.fromarray(np.clip(base + cloud_arr + speck, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im, 'RGBA')
    d.line((0, 0, 255, 0), fill=(104, 106, 104, 255), width=2)
    d.line((0, 0, 0, 255), fill=(104, 106, 104, 255), width=2)
    d.line((1, 1, 255, 1), fill=(164, 166, 164, 110), width=1)
    return im.filter(ImageFilter.GaussianBlur(0.35))


def make_wood():
    """Subtle birch/plywood grain for cutting table trim, lower shelf, and benches."""
    rng = np.random.default_rng(108)
    arr = np.full((128, 128, 3), BIRCH_COL, float)
    for y in range(128):
        arr[y, :, :] += math.sin(y * 0.35) * 6.0 + rng.normal(0, 3.0)
    arr += rng.normal(0, 2.5, (128, 128, 1))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.4))


def make_mirror():
    """Subtle tinted full-length tailor mirror with vertical sheen and soft diagonal reflection."""
    im = Image.new('RGB', (128, 256), (176, 192, 198))
    d = ImageDraw.Draw(im)
    for y in range(256):
        t = y / 255.0
        c = (int(164 + 34 * (1 - abs(t - 0.35))), int(180 + 34 * (1 - abs(t - 0.35))), int(188 + 32 * (1 - abs(t - 0.35))))
        d.line((0, y, 127, y), fill=c)
    # Soft diagonal light streaks
    d.polygon([(12, 0), (38, 0), (0, 120), (0, 80)], fill=(224, 234, 238))
    d.polygon([(78, 0), (96, 0), (0, 220), (0, 196)], fill=(214, 226, 232))
    return im.filter(ImageFilter.GaussianBlur(1.2))


def make_cinder_block():
    im = noise_img(128, 128, BLOCK_COL, 6, 103, 0.7)
    d = ImageDraw.Draw(im)
    joint = (122, 126, 124)
    for row in range(8):
        y = row * 16
        d.line((0, y, 128, y), fill=joint, width=1)
        off = 16 if row % 2 else 0
        for x in range(off, 128, 32):
            d.line((x, y, x, y + 16), fill=joint, width=1)
    return im


def make_ceiling():
    im = noise_img(128, 128, (132, 134, 134), 6, 104, 0.9)
    d = ImageDraw.Draw(im)
    d.line((0, 0, 127, 0), fill=(98, 100, 102), width=2)
    return im


def make_shutter():
    im = noise_img(128, 128, (168, 172, 176), 5, 105, 0.4)
    d = ImageDraw.Draw(im)
    for y in range(0, 128, 8):
        d.rectangle((0, y, 127, y + 2), fill=(116, 120, 124))
        d.rectangle((0, y + 3, 127, y + 4), fill=(198, 202, 206))
    return im


def make_garment_tex(base, accent, sequins=False, stripes=False, collar=True, seed=1):
    """Crisp fabric/garment swatch with optional collar/lapel, buttons, sequin sparkle or pinstripes."""
    im = noise_img(128, 256, base, 6, seed, 0.5)
    d = ImageDraw.Draw(im)
    rng = random.Random(seed + 50)
    if stripes:
        for x in range(6, 128, 12):
            d.line((x, 0, x, 255), fill=accent, width=1)
    if sequins:
        for _ in range(420):
            x, y = rng.randrange(4, 124), rng.randrange(4, 252)
            c = rng.choice((accent, (250, 246, 224), tuple(min(255, v + 58) for v in base)))
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=c)
    if collar:
        darker = tuple(max(0, v - 36) for v in base)
        d.polygon([(38, 0), (90, 0), (64, 72)], fill=(232, 228, 220))
        d.polygon([(52, 0), (76, 0), (64, 22)], fill=darker)
        d.line((64, 72, 64, 250), fill=darker, width=2)
        for by in (92, 122, 152, 182, 212):
            d.ellipse((59, by - 3, 69, by + 3), fill=accent)
        d.rectangle((0, 0, 5, 255), fill=darker)
        d.rectangle((122, 0, 127, 255), fill=darker)
    return im


def make_bowtie_board():
    """Dark pegboard packed with vivid casino bow ties, cummerbunds, and size labels."""
    im = Image.new('RGB', (512, 256), (48, 52, 56))
    d = ImageDraw.Draw(im)
    # Subtle pegboard holes
    for y in range(12, 256, 16):
        for x in range(12, 512, 16):
            d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(30, 32, 34))
    d.rectangle((6, 6, 505, 38), fill=CRIMSON)
    d.text((256, 22), 'BOW TIES  ·  CUMMERBUNDS  ·  GLOVES', font=font(20), fill=CREAM, anchor='mm')
    colours = [
        (26, 26, 28), CRIMSON, EMERALD, GOLD, NAVY, (198, 198, 206),
        (124, 34, 92), (34, 94, 134), (168, 52, 36), (222, 214, 188),
    ]
    for r, ry in enumerate((76, 132, 188)):
        for c in range(7):
            cx = 44 + c * 70
            col = colours[(r * 7 + c) % len(colours)]
            hi = tuple(min(255, v + 42) for v in col)
            # Cardboard backing card
            d.rectangle((cx - 24, ry - 20, cx + 24, ry + 20), fill=(230, 224, 210), outline=(140, 134, 122), width=1)
            # Classic bow-tie silhouette
            d.polygon([(cx - 19, ry - 11), (cx - 19, ry + 11), (cx - 2, ry + 3), (cx - 2, ry - 3)], fill=col)
            d.polygon([(cx + 19, ry - 11), (cx + 19, ry + 11), (cx + 2, ry + 3), (cx + 2, ry - 3)], fill=col)
            d.rectangle((cx - 4, ry - 5, cx + 4, ry + 5), fill=hi)
    # Bottom shelf strip label
    d.rectangle((8, 224, 503, 248), fill=(214, 178, 72))
    d.text((256, 236), 'SIGN OUT AT HATCH BEFORE SHIFT  ·  RETURN PRESSED', font=font(14), fill=INK, anchor='mm')
    return im


def make_thread_board():
    """East-wall industrial spool/thread cone rack with swatch cards."""
    im = Image.new('RGB', (512, 256), (62, 66, 70))
    d = ImageDraw.Draw(im)
    d.rectangle((4, 4, 507, 251), outline=(96, 102, 108), width=4)
    rng = random.Random(202)
    palette = [CRIMSON, EMERALD, GOLD, (238, 236, 226), (26, 28, 32), NAVY, (186, 84, 48), (144, 48, 122), (82, 132, 168), (212, 192, 112)]
    for row in range(4):
        y = 34 + row * 56
        d.rectangle((18, y + 20, 494, y + 26), fill=(116, 120, 124))
        for col in range(12):
            x = 34 + col * 40
            c = rng.choice(palette)
            d.polygon([(x - 10, y + 20), (x + 10, y + 20), (x + 6, y - 16), (x - 6, y - 16)], fill=c)
            d.ellipse((x - 5, y - 20, x + 5, y - 12), fill=(224, 218, 206))
            for sy in range(y - 10, y + 18, 5):
                d.line((x - 8, sy, x + 8, sy), fill=tuple(max(0, v - 28) for v in c), width=1)
    return im


def make_cutting_mat():
    im = Image.new('RGB', (256, 512), (48, 86, 74))
    d = ImageDraw.Draw(im)
    for x in range(0, 256, 16):
        w = 2 if x % 64 == 0 else 1
        d.line((x, 0, x, 511), fill=(96, 146, 126), width=w)
    for y in range(0, 512, 16):
        w = 2 if y % 64 == 0 else 1
        d.line((0, y, 255, y), fill=(96, 146, 126), width=w)
    # Faint white chalk marks / pattern guidelines
    d.polygon([(46, 90), (140, 80), (156, 205), (42, 212)], outline=(232, 228, 210), width=3)
    d.line((46, 140, 150, 140), fill=(232, 228, 210), width=1)
    return im


def make_locker_door():
    """Base industrial steel locker door without baked-in number (numbers added as crisp small strip badges)."""
    im = noise_img(128, 512, LOCKER_GREY, 5, 301, 0.4)
    d = ImageDraw.Draw(im)
    d.rectangle((4, 4, 123, 507), outline=LOCKER_DARK, width=4)
    # Louvred air vents top and bottom
    for y0 in (44, 412):
        for i in range(5):
            yy = y0 + i * 12
            d.rectangle((22, yy, 106, yy + 6), fill=(44, 52, 56))
            d.line((22, yy + 7, 106, yy + 7), fill=(138, 152, 156), width=1)
    # Blank cream plate area (individual number badges overlay crisply)
    d.rectangle((42, 118, 86, 144), fill=CREAM, outline=INK, width=2)
    # Handle recess + latch
    d.rectangle((92, 226, 110, 292), fill=(52, 58, 62))
    d.rectangle((97, 238, 105, 276), fill=STEEL_COL)
    return im


def make_num_strip():
    """Atlas of locker numbers 01..08 in one tiny texture (zero extra draw calls)."""
    im = Image.new('RGB', (512, 64), CREAM)
    d = ImageDraw.Draw(im)
    for i in range(8):
        x0 = i * 64
        d.rectangle((x0 + 2, 2, x0 + 61, 61), fill=CREAM, outline=INK, width=2)
        d.text((x0 + 32, 32), '%02d' % (i + 1), font=font(30), fill=INK, anchor='mm')
    return im


def sign_tex(name, size, bg, texts, border=None, face='arialbd'):
    w, h = size
    im = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((6, 6, w - 7, h - 7), outline=border, width=max(3, h // 26))
    for y, text, tall, col in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=col, anchor='mm')
    return p.texture(name, im)


def make_clock():
    im = Image.new('RGB', (256, 256), (44, 48, 52))
    d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 246, 246), fill=(238, 234, 220), outline=(86, 92, 98), width=10)
    for i in range(12):
        a = math.radians(i * 30 - 90)
        x0, y0 = 128 + 86 * math.cos(a), 128 + 86 * math.sin(a)
        x1, y1 = 128 + 102 * math.cos(a), 128 + 102 * math.sin(a)
        d.line((x0, y0, x1, y1), fill=INK, width=6 if i % 3 == 0 else 3)
    # 18:55 — evening casino shift changeover
    d.line((128, 128, 128 - 46, 128 + 38), fill=INK, width=8)     # hour ~7
    d.line((128, 128, 128 - 42, 128 - 74), fill=INK, width=5)     # minute 55
    d.line((128, 128, 128 + 56, 128 - 40), fill=CRIMSON, width=2) # second
    d.ellipse((120, 120, 136, 136), fill=INK)
    return im


def make_mat_rubber():
    im = Image.new('RGB', (64, 64), (48, 50, 52))
    d = ImageDraw.Draw(im)
    for y in range(2, 64, 8):
        d.rectangle((0, y, 63, y + 3), fill=(30, 32, 34))
    return im


# Register textures
FLOOR_T = p.texture('ul_floor', make_concrete_floor(), plain=True)
BLOCK_T = p.texture('ul_block', make_cinder_block(), plain=True)
PLAIN_T = p.texture('ul_plain', noise_img(64, 64, (238, 238, 238), 3, 99, 0.4), plain=True)
WOOD_T = p.texture('ul_wood', make_wood(), plain=True)
CEIL_T = p.texture('ul_ceil', make_ceiling(), plain=True)
SHUTTER_T = p.texture('ul_shutter', make_shutter(), plain=True)
BOWTIE_T = p.texture('ul_bowties', make_bowtie_board())
THREAD_T = p.texture('ul_threads', make_thread_board())
CUTMAT_T = p.texture('ul_cutmat', make_cutting_mat(), plain=True)
CLOCK_T = p.texture('ul_clock', make_clock())
RUBBER_T = p.texture('ul_rubber', make_mat_rubber(), plain=True)
MIRROR_T = p.texture('ul_mirror', make_mirror(), plain=True)
NUMS_T = p.texture('ul_nums', make_num_strip())

# Garment swatch textures (waistcoats, shirts, sequins)
G_WAIST_RED = p.texture('ul_w_red', make_garment_tex(CRIMSON, GOLD, seed=1))
G_WAIST_GRN = p.texture('ul_w_grn', make_garment_tex(EMERALD, GOLD, seed=2))
G_SHIRT_WHT = p.texture('ul_s_wht', make_garment_tex((234, 232, 224), (42, 44, 48), stripes=True, seed=3))
G_SEQ_GOLD = p.texture('ul_q_gld', make_garment_tex((176, 134, 40), (248, 226, 132), sequins=True, seed=4))
G_SEQ_SILV = p.texture('ul_q_slv', make_garment_tex((128, 136, 152), (242, 246, 252), sequins=True, seed=5))
G_TUX_BLK = p.texture('ul_t_blk', make_garment_tex((34, 36, 42), (168, 174, 184), seed=6))
G_SEQ_RUBY = p.texture('ul_q_rby', make_garment_tex((138, 28, 56), (246, 198, 210), sequins=True, seed=7))
G_SEQ_BOLT = p.texture('ul_q_bolt', make_garment_tex((138, 28, 56), (246, 198, 210), sequins=True, collar=False, seed=8))

# Locker door texture (re-use single base door + crisp 01..08 atlas number badges)
LOCKER_T = p.texture('ul_locker', make_locker_door())

# Signage
sign_tex('ul_ext_sign', (512, 128), (34, 44, 48), [
    (0.36, 'SILVER STAR UNIFORMS', .34, CREAM),
    (0.74, 'CASINO STAFF  ·  TAILORING  ·  ALTERATIONS', .16, MUSTARD),
], border=MUSTARD, face='arialbd')
sign_tex('ul_hatch_sign', (512, 128), (38, 48, 52), [
    (0.50, 'UNIFORM ISSUE & RETURNS', .42, CREAM),
], border=MUSTARD, face='arialbd')
sign_tex('ul_staff_only', (256, 64), CRIMSON, [(0.50, 'STAFF ONLY', .52, CREAM)], border=CREAM)
sign_tex('ul_rules', (256, 256), CREAM, [
    (0.15, 'SHIFT PICKUP', .14, INK),
    (0.34, '1. Show staff badge', .095, INK),
    (0.50, '2. Sign out waistcoat', .095, INK),
    (0.66, '3. Return bow ties', .095, INK),
    (0.84, 'Torn hems? Tell Rosa', .09, CRIMSON),
], border=DARK_IRON)
sign_tex('ul_roster', (256, 256), (236, 232, 218), [
    (0.13, 'SHIFT ROSTER', .14, NAVY),
    (0.31, '06-14   M. Delgado', .095, INK),
    (0.46, '14-22   R. Kowalski', .095, INK),
    (0.61, '18-02   T. Sato', .095, INK),
    (0.76, '22-06   E. Brooks', .095, INK),
    (0.90, 'Tailor  H. Navarro', .09, EMERALD),
], border=DARK_IRON)
# One small joke in the room: locker lost-and-found note
sign_tex('ul_joke', (256, 128), (242, 234, 186), [
    (0.24, 'LOST & FOUND', .18, CRIMSON),
    (0.53, '1 lime sequin waistcoat (XXL)', .115, INK),
    (0.79, 'Owner must explain to Frank', .115, INK),
], border=INK)
sign_tex('ul_sizes', (256, 64), (36, 40, 44), [(0.50, 'S  ·  M  ·  L  ·  XL  ·  XXL', .38, MUSTARD)], border=MUSTARD)
sign_tex('ul_clip', (128, 128), CREAM, [
    (0.18, 'SIGN-OUT', .16, INK),
    (0.40, 'V. Cruz  #14', .12, NAVY),
    (0.58, 'A. Hale  #08', .12, NAVY),
    (0.76, 'D. Park  #21', .12, NAVY),
])

STEEL = sets.STEEL
PAINT = PLAIN_T


# ---------------------------------------------------------------------------------------------------- cut vgnlowbuild17
# Only cut the west bay cavity (collision) and the recessed storefront opening (visual + collision).
# Leave east bomb garage (x >= 1.74) and the exterior silhouette completely untouched.
STORE_VIS = ((SF_X0, -12.22, GROUND - 0.02), (SF_X1, Y0 + 0.05, SF_TOP))
STORE_COL = ((SF_X0, OUT_S - 0.08, GROUND - 0.05), (SF_X1, Y0 + 0.08, SF_TOP))
ROOM_COL = ((X0 - 0.02, Y0 - 0.02, GROUND - 0.02), (X1 + 0.06, Y1 + 0.02, C + 0.02))

parts = [cut.part(q, *STORE_VIS, **p.in_building(B)) for q in B.parts]
# Clean reveal faces on the front wall around the storefront opening
parts.append(cut.frame((SF_X0, -12.22, GROUND), (SF_X1, Y0, SF_TOP), 1, 'hilcouwall1', uv=0.25))

solid = cut.collision(B.collision, *ROOM_COL, **p.in_building(B))
solid = cut.collision(solid, *STORE_COL, **p.in_building(B))
p.change_building(parts, solid)
B = p.building


# ---------------------------------------------------------------------------------------------------- concrete room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, tex, tile=1.4, light=1.0, col=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), tex, col, tile, light=light)


def wall_plane(axis, at, a0, a1, facing, z0=F, z1=C, holes=(), tex=BLOCK_T, col=(244, 246, 244), tile=1.5):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z0
        for g0, g1 in gaps + [(z1, z1)]:
            zt = min(g0, z1)
            if zt - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, zt), pt(u0, zt)], normal, tex, col, tile)
            z = max(z, g1)
    # Slim dark industrial rubber cove skirting at floor level
    for u0, u1 in zip(cuts, cuts[1:]):
        if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < z0 + 0.06 for h in holes):
            v0, v1 = sorted((at, at + 0.022 * facing))
            lo, hi = ((v0, u0, z0), (v1, u1, z0 + 0.10)) if axis == 0 else ((u0, v0, z0), (u1, v1, z0 + 0.10))
            m.box(lo, hi, RUBBER_T, (72, 74, 76))


def solid_plane(axis, at, a0, a1, out, z0=F, z1=C, thick=0.10, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z0
        for g0, g1 in gaps + [(z1, z1)]:
            if g0 - z > 0.005:
                v0, v1 = sorted((at, at + thick * out))
                lo, hi = ((v0, u0, z), (v1, u1, g0)) if axis == 0 else ((u0, v0, z), (u1, v1, g0))
                m.solid(lo, hi)
            z = max(z, g1)


# Floor + threshold extending cleanly out to outer wall face + subtle ramp lip to asphalt
flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 1.8)
flat(SF_X0, OUT_S, SF_X1, Y0, F, True, FLOOR_T, 1.8)
# Subtle aluminum threshold strip + bevelled step down to ground (-3.773) at outer storefront edge
m.box((SF_X0, OUT_S - 0.02, GROUND), (SF_X1, OUT_S + 0.06, F + 0.004), STEEL, ALUM_COL)
# Floor slab collision (keep east edge <= X1 + 0.08 so room stays >2.0 m clear of bomb garage blob2)
m.solid((X0 - 0.12, OUT_S - 0.02, GROUND - 0.12), (X1 + 0.06, Y1 + 0.10, F))

# Bright concrete ceiling (light=1.35 gives the crisp fluorescent back-of-house feel)
flat(X0, Y0, X1, Y1, C, False, CEIL_T, 2.2, light=1.35)
# 3 structural concrete ceiling ribs
for ry in (-8.0, -3.5, 0.2):
    m.box((X0, ry - 0.14, C - 0.24), (X1, ry + 0.14, C), CEIL_T, (176, 178, 178))
# Exposed galvanized sheet-metal HVAC duct running north-south overhead
m.box((-4.55, Y0 + 0.60, C - 0.34), (-3.95, Y1 - 0.20, C - 0.04), STEEL, (166, 172, 176))
for dy in (-10.0, -6.5, -2.5, 0.0):
    m.box((-4.57, dy - 0.03, C - 0.36), (-3.93, dy + 0.03, C - 0.02), STEEL, (120, 126, 130))
# Vertical steel electrical conduits on walls
for cx, cy in ((X0 + 0.02, -4.8), (X0 + 0.02, -1.0), (X1 - 0.02, -5.8), (X1 - 0.02, -2.2)):
    m.rod((cx, cy, F + 0.10), (cx, cy, C), 0.018, STEEL, (108, 114, 118), sides=6)

# Outer shell walls
south_holes = [(SF_X0, SF_X1, F, SF_TOP)]
wall_plane(0, X0, Y0, Y1, 1)
wall_plane(0, X1, Y0, Y1, -1)
wall_plane(1, Y1, X0, X1, -1)
wall_plane(1, Y0, X0, X1, 1, holes=south_holes)
solid_plane(0, X0, Y0, Y1, -1, thick=0.10)
solid_plane(0, X1, Y0, Y1, 1, thick=0.06)
solid_plane(1, Y1, X0, X1, 1, thick=0.10)
solid_plane(1, Y0, X0, X1, -1, thick=0.10, holes=south_holes)

# Subtle yellow-grey queue tape on concrete floor in front of dealer collection hatch
m.box((HATCH_X0 + 0.10, -8.92, F), (HATCH_X1 - 0.10, -8.84, F + 0.004), PLAIN_T, (198, 172, 62))
# Ribbed entrance doormat right inside the glass double doors
m.box((-4.15, -11.98, F), (-1.75, -11.02, F + 0.006), RUBBER_T, (64, 66, 68))

# Cinder-block partition wall with open dealer collection hatch & framed 1.45 m staff doorway on east side
PY0, PY1 = PART_Y - 0.12, PART_Y + 0.12
# Left solid pier (west wall to hatch)
m.box((X0, PY0, F), (HATCH_X0, PY1, C), BLOCK_T, (240, 244, 242), solid=True)
# Under-hatch kneewall
m.box((HATCH_X0, PY0, F), (HATCH_X1, PY1, HATCH_Z0 - 0.04), BLOCK_T, (240, 244, 242), solid=True)
# Over-hatch header
m.box((HATCH_X0, PY0, HATCH_Z1), (HATCH_X1, PY1, C), BLOCK_T, (240, 244, 242), solid=True)
# Right solid pier (hatch to open staff doorway)
m.box((HATCH_X1, PY0, F), (PART_X1, PY1, C), BLOCK_T, (240, 244, 242), solid=True)
# Concrete lintel header above staff doorway (supports STAFF ONLY sign cleanly on both sides!)
m.box((PART_X1, PY0, STAFF_TOP), (X1, PY1, C), BLOCK_T, (240, 244, 242), solid=True)
# Steel channel frame around the open staff doorway
m.box((PART_X1 - 0.04, PY0 - 0.02, F), (PART_X1 + 0.03, PY1 + 0.02, STAFF_TOP), STEEL, DARK_IRON)
m.box((PART_X1 - 0.04, PY0 - 0.02, STAFF_TOP - 0.04), (X1, PY1 + 0.02, STAFF_TOP + 0.03), STEEL, DARK_IRON)
# Brushed stainless-steel hatch countertop + frame + half-raised corrugated steel shutter
m.box((HATCH_X0 - 0.06, PART_Y - 0.28, HATCH_Z0 - 0.04), (HATCH_X1 + 0.06, PART_Y + 0.28, HATCH_Z0), STEEL, STEEL_COL, solid=True)
m.box((HATCH_X0 - 0.04, PY0 - 0.01, HATCH_Z0), (HATCH_X0 + 0.03, PY1 + 0.01, HATCH_Z1), STEEL, DARK_IRON)
m.box((HATCH_X1 - 0.03, PY0 - 0.01, HATCH_Z0), (HATCH_X1 + 0.04, PY1 + 0.01, HATCH_Z1), STEEL, DARK_IRON)
# Partially raised rolling steel shutter hanging down inside top of hatch
m.box((HATCH_X0 + 0.03, PART_Y - 0.025, HATCH_Z1 - 0.30), (HATCH_X1 - 0.03, PART_Y + 0.025, HATCH_Z1), SHUTTER_T, (232, 236, 238))
m.box((HATCH_X0 + 0.03, PART_Y - 0.04, HATCH_Z1 - 0.33), (HATCH_X1 - 0.03, PART_Y + 0.04, HATCH_Z1 - 0.30), STEEL, DARK_IRON)
# Brass service bell & stack of folded bow-tie boxes on hatch ledge
m.rod((-3.75, PART_Y - 0.14, HATCH_Z0), (-3.75, PART_Y - 0.14, HATCH_Z0 + 0.055), 0.052, STEEL, GOLD, sides=10)
m.rod((-3.75, PART_Y - 0.14, HATCH_Z0 + 0.055), (-3.75, PART_Y - 0.14, HATCH_Z0 + 0.072), 0.016, STEEL, GOLD, sides=8)
for bi in range(3):
    m.box((-5.62 + bi * 0.015, PART_Y - 0.16, HATCH_Z0 + bi * 0.042), (-5.26 + bi * 0.015, PART_Y + 0.12, HATCH_Z0 + (bi + 1) * 0.042),
          PLAIN_T, ((224, 218, 204), (214, 198, 178), (228, 224, 212))[bi])
# Dealer sign-out clipboard on hatch counter
m.box((-4.52, PART_Y - 0.22, HATCH_Z0), (-4.24, PART_Y + 0.06, HATCH_Z0 + 0.012), WOOD_T, (186, 152, 108))
m.face([(-4.50, PART_Y - 0.20, HATCH_Z0 + 0.014), (-4.26, PART_Y - 0.20, HATCH_Z0 + 0.014),
        (-4.26, PART_Y + 0.04, HATCH_Z0 + 0.014), (-4.50, PART_Y + 0.04, HATCH_Z0 + 0.014)],
       (0, 0, 1), 'ul_clip', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
m.make()

# Steel cash box & desk telephone on hatch counter (clerk side / corner)
sets.till(p, (-5.50, PART_Y + 0.14, HATCH_Z0), 270, kind='cash_box', seed=11)
sets.telephone(p, (-3.45, PART_Y + 0.14, HATCH_Z0), 270, (48, 52, 56), seed=12)

# ---------------------------------------------------------------------------------------------------- aluminum glass storefront & double doors
sets.glass(p)
frames = sets.Set(p, 'storefront', (0, 0, 0), 270, 0)
fm = frames.mesh
glass_set = sets.Set(p, 'storefront_glass', (0, 0, 0), 270, 0)
gm = glass_set.mesh

# Outer perimeter aluminum frame
fm.box((SF_X0, DOOR_Y - 0.045, GROUND), (SF_X0 + 0.055, DOOR_Y + 0.045, SF_TOP), STEEL, ALUM_COL)
fm.box((SF_X1 - 0.055, DOOR_Y - 0.045, GROUND), (SF_X1, DOOR_Y + 0.045, SF_TOP), STEEL, ALUM_COL)
fm.box((SF_X0, DOOR_Y - 0.045, SF_TOP - 0.055), (SF_X1, DOOR_Y + 0.045, SF_TOP), STEEL, ALUM_COL)
# Vertical mullions flanking double doors
fm.box((DOOR_LX - 0.05, DOOR_Y - 0.045, GROUND), (DOOR_LX, DOOR_Y + 0.045, SF_TOP), STEEL, ALUM_COL)
fm.box((DOOR_RX, DOOR_Y - 0.045, GROUND), (DOOR_RX + 0.05, DOOR_Y + 0.045, SF_TOP), STEEL, ALUM_COL)
# Transom rail above doors (matching DOOR_TOP)
fm.box((SF_X0, DOOR_Y - 0.045, DOOR_TOP), (SF_X1, DOOR_Y + 0.045, DOOR_TOP + 0.055), STEEL, ALUM_COL)
# Horizontal mid-rails on sidelights
for sx0, sx1 in ((SF_X0 + 0.055, DOOR_LX - 0.05), (DOOR_RX + 0.05, SF_X1 - 0.055)):
    fm.box((sx0, DOOR_Y - 0.035, F + 1.05), (sx1, DOOR_Y + 0.035, F + 1.095), STEEL, ALUM_COL)
    fm.box((sx0, DOOR_Y - 0.035, F), (sx1, DOOR_Y + 0.035, F + 0.045), STEEL, ALUM_COL)

# Glass panes (left sidelight, right sidelight, transom above doors)
for gx0, gx1, gz0, gz1 in (
    (SF_X0 + 0.055, DOOR_LX - 0.05, F + 0.045, SF_TOP - 0.055),
    (DOOR_RX + 0.05, SF_X1 - 0.055, F + 0.045, SF_TOP - 0.055),
    (DOOR_LX, DOOR_RX, DOOR_TOP + 0.055, SF_TOP - 0.055),
):
    gm.face([(gx0, DOOR_Y, gz0), (gx1, DOOR_Y, gz0), (gx1, DOOR_Y, gz1), (gx0, DOOR_Y, gz1)],
            (0, -1, 0), 'a51_glass', (206, 220, 224), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    gm.solid((gx0, DOOR_Y - 0.025, gz0), (gx1, DOOR_Y + 0.025, gz1))
fm.make()
gm.make(glass=True)

# Real swinging double glass doors (shop_narrow: 0.95 x 2.10 each; 2 cm gap in the middle so leaves never hit each other)
door_l = p.door('shop_narrow', (DOOR_LX, DOOR_Y, F), 0)
door_r = p.door('shop_narrow', (DOOR_RX, DOOR_Y, F), 180)

# Exterior storefront enamel signboard cleanly mounted between glass door top (-0.80) and Welding&Weddings sign (+1.04)
_sw, _sh, _sd = 4.40, 0.56, 0.04
_sv = np.array([
    [-_sw / 2, -_sd, 0.0], [_sw / 2, -_sd, 0.0], [_sw / 2, -_sd, _sh], [-_sw / 2, -_sd, _sh],
    [-_sw / 2, 0.01, 0.0], [_sw / 2, 0.01, 0.0], [_sw / 2, 0.01, _sh], [-_sw / 2, 0.01, _sh],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [1, 1], [0, 1], [0, 0], [1, 0]], float)
_sn = np.array([[0, -1, 0]] * 4 + [[0, 1, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [dff.material('ul_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
          dff.material(BLOCK_T, (*DARK_IRON, 255), (1.0, 0.0, 1.0))]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (-2.95, OUT_S, -0.64))


# ---------------------------------------------------------------------------------------------------- hero helper: uniform rails
def uniform_rail(name, cx, cy, length, facing, garments, seed=0):
    """Heavy steel rolling garment rail packed with hanging waistcoats, shirts, or sequined jackets."""
    s = sets.Set(p, name, (cx, cy, F), facing, seed)
    rm = s.mesh
    hl = length / 2
    # Steel wheeled base frame & uprights
    for sx in (-hl + 0.06, hl - 0.06):
        rm.box((sx - 0.03, -0.26, 0.05), (sx + 0.03, 0.26, 0.09), STEEL, DARK_IRON)
        for wy in (-0.20, 0.20):
            rm.rod((sx, wy - 0.02, 0.035), (sx, wy + 0.02, 0.035), 0.035, RUBBER_T, (40, 42, 44), sides=6)
        rm.rod((sx, 0, 0.09), (sx, 0, 1.82), 0.024, STEEL, STEEL_COL, sides=8)
    rm.box((-hl + 0.06, -0.02, 0.07), (hl - 0.06, 0.02, 0.11), STEEL, DARK_IRON)
    # Hanging bar & top size tag bar
    rm.rod((-hl + 0.04, 0, 1.80), (hl - 0.04, 0, 1.80), 0.022, STEEL, STEEL_COL, sides=8)
    rm.box((-0.42, -0.018, 1.86), (0.42, 0.018, 2.02), STEEL, DARK_IRON,
           faces={'y': dict(texture='ul_sizes', colour=(255, 255, 255), fit=True)})
    # Densely packed hanging garments (varied widths, heights & slight sway for realism)
    rng = random.Random(seed)
    x = -hl + 0.16
    idx = 0
    while x < hl - 0.22:
        tex, col, h_len = garments[idx % len(garments)]
        gw = 0.22 + rng.uniform(-0.02, 0.03)
        if x + gw > hl - 0.14:
            break
        gz_top = 1.73
        gz_bot = gz_top - h_len + rng.uniform(-0.03, 0.03)
        gd = 0.17 + rng.uniform(-0.02, 0.02)
        # Wire hanger neck
        rm.rod((x + gw / 2, 0, gz_top), (x + gw / 2, 0, 1.80), 0.008, STEEL, STEEL_COL, sides=5)
        # Garment body (front/back crisp fabric print!)
        rm.box((x + 0.015, -gd, gz_bot), (x + gw - 0.015, gd, gz_top), tex, col, fit=True)
        x += gw + 0.015
        idx += 1
    rm.solid((-hl, -0.26, 0), (hl, 0.26, 1.84))
    s.occupies((-hl, -0.26, 0), (hl, 0.26, 2.02))
    rm.make()


# ---------------------------------------------------------------------------------------------------- hero helper: steel locker bank
def locker_bank(name, x, y, count, facing, open_idx=None, joke=False, seed=0):
    """Bank of industrial steel staff lockers (0.40 m wide each, 0.48 m deep, 1.92 m tall)."""
    s = sets.Set(p, name, (x, y, F), facing, seed)
    lm = s.mesh
    w_unit = 0.40
    total = count * w_unit
    x0 = -total / 2
    # Main carcass body & plinth
    lm.box((x0, -0.48, 0.06), (x0 + total, -0.02, 1.92), PLAIN_T, LOCKER_GREY)
    lm.box((x0, -0.46, 0.0), (x0 + total, -0.02, 0.06), STEEL, DARK_IRON)
    for i in range(count):
        lx0 = x0 + i * w_unit + 0.01
        lx1 = x0 + (i + 1) * w_unit - 0.01
        cx = (lx0 + lx1) / 2
        u0, u1 = (i % 8) / 8.0, ((i % 8) + 1) / 8.0
        if i == open_idx:
            # Dark interior cavity with shelf, folded waistcoat, and ajar door
            lm.box((lx0 + 0.01, -0.46, 0.08), (lx1 - 0.01, -0.04, 1.88), PLAIN_T, (38, 42, 46))
            lm.box((lx0 + 0.02, -0.44, 1.48), (lx1 - 0.02, -0.05, 1.51), STEEL, (112, 120, 124))
            lm.box((lx0 + 0.06, -0.34, 1.51), (lx1 - 0.08, -0.10, 1.62), G_WAIST_RED, (255, 255, 255), fit=True)
            ang = math.radians(28)
            dw = lx1 - lx0
            dx, dy = dw * math.cos(ang), -dw * math.sin(ang)
            q_out = [(lx0, -0.48, 0.08), (lx0 + dx, -0.48 + dy, 0.08), (lx0 + dx, -0.48 + dy, 1.90), (lx0, -0.48, 1.90)]
            q_in = list(reversed(q_out))
            lm.face(q_out, (-math.sin(ang), -math.cos(ang), 0), LOCKER_T, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
            lm.face(q_in, (math.sin(ang), math.cos(ang), 0), PLAIN_T, LOCKER_DARK)
            # Number badge on ajar door
            b0, b1 = 0.36, 0.64
            lm.face([(lx0 + dx * b0, -0.48 + dy * b0 - 0.004, 1.38), (lx0 + dx * b1, -0.48 + dy * b1 - 0.004, 1.38),
                     (lx0 + dx * b1, -0.48 + dy * b1 - 0.004, 1.48), (lx0 + dx * b0, -0.48 + dy * b0 - 0.004, 1.48)],
                    (-math.sin(ang), -math.cos(ang), 0), NUMS_T, uv=[(u0, 1), (u1, 1), (u1, 0), (u0, 0)])
        else:
            lm.box((lx0, -0.495, 0.08), (lx1, -0.475, 1.90), LOCKER_T, (255, 255, 255),
                   faces={'y': dict(texture=LOCKER_T, colour=(255, 255, 255), fit=True)})
            lm.face([(cx - 0.06, -0.500, 1.38), (cx + 0.06, -0.500, 1.38),
                     (cx + 0.06, -0.500, 1.48), (cx - 0.06, -0.500, 1.48)],
                    (0, -1, 0), NUMS_T, uv=[(u0, 1), (u1, 1), (u1, 0), (u0, 0)])
            if joke and i == 3:
                lm.face([(lx0 + 0.04, -0.502, 1.12), (lx1 - 0.04, -0.502, 1.12),
                         (lx1 - 0.04, -0.502, 1.32), (lx0 + 0.04, -0.502, 1.32)],
                        (0, -1, 0), 'ul_joke', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    lm.solid((x0, -0.50, 0.0), (x0 + total, 0.0, 1.92))
    s.occupies((x0, -0.50, 0.0), (x0 + total, 0.0, 1.92))
    lm.make()


def bench(name, x, y, length, facing, seed=0):
    s = sets.Set(p, name, (x, y, F), facing, seed)
    bm = s.mesh
    hl = length / 2
    for lx in (-hl + 0.14, hl - 0.14):
        bm.box((lx - 0.03, -0.18, 0.0), (lx + 0.03, 0.18, 0.43), STEEL, DARK_IRON)
    bm.box((-hl + 0.14, -0.025, 0.16), (hl - 0.14, 0.025, 0.20), STEEL, DARK_IRON)
    for sy in (-0.15, -0.05, 0.05, 0.15):
        bm.box((-hl, sy - 0.042, 0.43), (hl, sy + 0.042, 0.47), WOOD_T, (228, 212, 188))
    bm.solid((-hl, -0.20, 0), (hl, 0.20, 0.47))
    s.occupies((-hl, -0.20, 0), (hl, 0.20, 0.47))
    bm.make()


# ---------------------------------------------------------------------------------------------------- steam iron & pressing row
def steam_iron(mesh, cx, cy, z, body_col=(182, 46, 44)):
    """Compact commercial steam iron with stainless soleplate, tank, and handle."""
    mesh.box((cx - 0.06, cy - 0.12, z), (cx + 0.06, cy + 0.12, z + 0.018), STEEL, STEEL_COL)
    mesh.box((cx - 0.05, cy - 0.10, z + 0.018), (cx + 0.05, cy + 0.08, z + 0.08), PLAIN_T, body_col)
    mesh.box((cx - 0.025, cy - 0.09, z + 0.08), (cx + 0.025, cy + 0.09, z + 0.125), STEEL, (38, 40, 44))


def ironing_board(name, cx, cy, facing, garment=None, seed=0):
    s = sets.Set(p, name, (cx, cy, F), facing, seed)
    im = s.mesh
    # Folding X-legs
    for sx in (-0.42, 0.42):
        im.rod((sx, -0.18, 0.02), (-sx * 0.55, -0.18, 0.85), 0.02, STEEL, (112, 118, 122), sides=6)
        im.rod((sx, 0.18, 0.02), (-sx * 0.55, 0.18, 0.85), 0.02, STEEL, (112, 118, 122), sides=6)
        im.rod((sx, -0.21, 0.02), (sx, 0.21, 0.02), 0.022, RUBBER_T, (42, 44, 46), sides=6)
    # Padded canvas board + tapered nose
    im.box((-0.68, -0.22, 0.85), (0.48, 0.22, 0.90), PLAIN_T, (214, 218, 216))
    im.box((0.48, -0.15, 0.85), (0.72, 0.15, 0.90), PLAIN_T, (214, 218, 216))
    # Perforated steel iron rest pad at rear
    im.box((-0.78, -0.16, 0.86), (-0.54, 0.16, 0.91), STEEL, DARK_IRON)
    steam_iron(im, -0.64, 0.0, 0.91, body_col=CRIMSON if seed % 2 == 0 else NAVY)
    # Plastic distilled-water jug on lower floor beside board
    im.box((-0.48, -0.16, 0.0), (-0.30, 0.02, 0.26), PLAIN_T, (186, 210, 224))
    im.rod((-0.39, -0.07, 0.26), (-0.39, -0.07, 0.30), 0.028, PLAIN_T, (52, 86, 146), sides=6)
    if garment:
        im.box((-0.24, -0.18, 0.90), (0.44, 0.18, 0.925), garment[0], garment[1], fit=True)
    im.solid((-0.78, -0.24, 0.0), (0.72, 0.24, 0.92))
    s.occupies((-0.78, -0.24, 0.0), (0.72, 0.24, 1.15))
    im.make()


def garment_steamer(name, cx, cy, facing, seed=0):
    s = sets.Set(p, name, (cx, cy, F), facing, seed)
    sm = s.mesh
    # Wheeled steel boiler base
    sm.box((-0.24, -0.22, 0.05), (0.24, 0.22, 0.44), STEEL, (112, 120, 124))
    sm.rod((0.12, -0.12, 0.44), (0.12, -0.12, 0.56), 0.085, PLAIN_T, (188, 212, 226), sides=8)
    sm.rod((-0.14, -0.22, 0.32), (-0.14, -0.25, 0.32), 0.045, PLAIN_T, CREAM, sides=8)
    for wx in (-0.18, 0.18):
        for wy in (-0.16, 0.16):
            sm.rod((wx, wy - 0.015, 0.03), (wx, wy + 0.015, 0.03), 0.03, RUBBER_T, (38, 40, 42), sides=6)
    # Chrome upright pole & coat hanger with sloped shoulders + hanging gold sequined jacket
    sm.rod((0, 0.14, 0.44), (0, 0.14, 1.94), 0.018, STEEL, STEEL_COL, sides=8)
    sm.rod((-0.24, 0.10, 1.80), (0, 0.10, 1.90), 0.014, STEEL, STEEL_COL, sides=6)
    sm.rod((0, 0.10, 1.90), (0.24, 0.10, 1.80), 0.014, STEEL, STEEL_COL, sides=6)
    sm.box((-0.23, 0.02, 1.06), (0.23, 0.20, 1.79), G_SEQ_GOLD, (255, 255, 255), fit=True)
    # Black coiled steam hose leading up to nozzle
    sm.rod((-0.14, 0.0, 0.44), (-0.28, -0.18, 1.24), 0.018, RUBBER_T, (38, 40, 44), sides=6)
    sm.box((-0.34, -0.24, 1.22), (-0.22, -0.14, 1.36), STEEL, DARK_IRON)
    sm.solid((-0.28, -0.24, 0.0), (0.28, 0.24, 1.94))
    s.occupies((-0.28, -0.24, 0.0), (0.28, 0.24, 1.94))
    sm.make()


def waste_bin(name, cx, cy):
    """Realistic compact dark-steel workshop wastebasket (0.42 x 0.34 x 0.56 m)."""
    s = sets.Set(p, name, (cx, cy, F), 270, 58)
    wm = s.mesh
    wm.box((-0.21, -0.17, 0.0), (0.21, 0.17, 0.54), STEEL, (68, 72, 76), solid=True)
    wm.box((-0.23, -0.19, 0.52), (0.23, 0.19, 0.56), STEEL, (46, 50, 54))
    wm.box((-0.17, -0.13, 0.54), (0.17, 0.13, 0.562), PLAIN_T, (30, 32, 34))
    s.occupies((-0.23, -0.19, 0.0), (0.23, 0.19, 0.56))
    wm.make()


# ---------------------------------------------------------------------------------------------------- PLACE INTERIOR FURNISHINGS
# --- LOBBY (south of hatch partition, y = -12.15..-7.97)
# 4 dealer lockers along east lobby wall + bench west of storefront (clear of SW boxes)
locker_bank('lobby lockers', X1 - 0.01, -10.55, 4, facing=180, open_idx=0, seed=21)
bench('lobby bench', -6.30, Y0 + 0.30, 1.55, facing=90, seed=22)

# Bow-tie & cummerbund pegboard display on west lobby wall + 2 delivery cardboard boxes in SW corner
bt_s = sets.Set(p, 'bowtie wall', (X0 + 0.01, -9.80, F), 0, 23)
bt_s.mesh.box((-1.35, -0.08, 0.88), (1.35, 0.0, 2.26), STEEL, DARK_IRON)
bt_s.mesh.face([(-1.31, -0.085, 0.92), (1.31, -0.085, 0.92), (1.31, -0.085, 2.22), (-1.31, -0.085, 2.22)],
               (0, -1, 0), BOWTIE_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
# Small stainless counter lip beneath display holding spare white gloves & visor boxes
bt_s.mesh.box((-1.35, -0.28, 0.82), (1.35, 0.0, 0.88), STEEL, STEEL_COL, solid=True)
bt_s.occupies((-1.35, -0.28, 0.80), (1.35, 0.0, 2.28))
bt_s.mesh.make()

# Full-length tailor fitting mirror on south face of partition left of hatch
mir_s = sets.Set(p, 'fitting mirror', (-7.12, PART_Y - 0.13, F), 270, 24)
mir_s.mesh.box((-0.56, -0.04, 0.24), (0.56, 0.0, 2.18), STEEL, STEEL_COL)
mir_s.mesh.face([(-0.50, -0.046, 0.30), (0.50, -0.046, 0.30), (0.50, -0.046, 2.12), (-0.50, -0.046, 2.12)],
                (0, -1, 0), MIRROR_T, light=1.18)
mir_s.mesh.make()

# Stacked cardboard garment shipping boxes tucked in SW corner (1220)
def prop(num, x, y, facing, z=F, collide=True, force_box=None):
    s = sets.Set(p, 'prop %d %.1f %.1f' % (num, x, y), (x, y, z), facing, num)
    th = s.game(num, 0, 0, 0)
    if force_box:
        s.mesh.solid(*force_box)
        s.occupies(*force_box)
        s.mesh.make()
    elif collide:
        s.solid_game(th, 0, 0)
        s.mesh.make()
    return th

prop(1220, -7.88, -11.65, 12, z=F + 0.34)
prop(1220, -7.88, -11.65, 5, z=F + 1.02)

# --- TAILORING FLOOR: 4 endless parallel uniform rails + 4.0 m back wall rail
WAISTCOATS = [(G_WAIST_RED, (255, 255, 255), 0.72), (G_WAIST_GRN, (255, 255, 255), 0.70), (G_TUX_BLK, (255, 255, 255), 0.76)]
SHIRTS = [(G_SHIRT_WHT, (255, 255, 255), 0.80), (G_TUX_BLK, (255, 255, 255), 0.84), (G_WAIST_RED, (255, 255, 255), 0.72)]
SEQUINS = [(G_SEQ_GOLD, (255, 255, 255), 0.88), (G_SEQ_SILV, (255, 255, 255), 0.86), (G_SEQ_RUBY, (255, 255, 255), 0.90)]
MIXED = [(G_SEQ_GOLD, (255, 255, 255), 0.86), (G_WAIST_GRN, (255, 255, 255), 0.72), (G_SEQ_SILV, (255, 255, 255), 0.84), (G_WAIST_RED, (255, 255, 255), 0.72)]

uniform_rail('rail waistcoats', -6.65, -5.85, 2.70, 270, WAISTCOATS, seed=31)
uniform_rail('rail shirts',     -6.65, -3.95, 2.70, 270, SHIRTS, seed=32)
uniform_rail('rail sequins',    -6.65, -2.05, 2.70, 270, SEQUINS, seed=33)
uniform_rail('rail evening',    -6.65, -0.15, 2.70, 270, MIXED, seed=34)
uniform_rail('rail back wall',  -6.10, Y1 - 0.30, 4.00, 270, SEQUINS + WAISTCOATS, seed=35)

# --- LONG CUTTING TABLE (4.00 m x 1.30 m x 0.88 m) with fabric bolts, unrolled cloth, shears, bow-tie tray & sewing machine
ct = sets.Set(p, 'cutting table', (-3.22, -3.35, F), 270, 40)
cm = ct.mesh
# Steel frame legs & cross-braces
for lx in (-0.59, 0.53):
    for ly in (-1.92, -0.64, 0.64, 1.86):
        cm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.84), STEEL, DARK_IRON)
# Lower wooden storage shelf stacked with folded bolts of casino fabric
cm.box((-0.58, -1.90, 0.22), (0.58, 1.90, 0.26), WOOD_T, (216, 196, 168))
bolt_specs = [
    (-0.34, -1.35, CRIMSON), (-0.34, -0.75, EMERALD), (-0.34, -0.15, GOLD),
    (0.24, -1.25, NAVY), (0.24, -0.55, (38, 40, 44)), (0.24, 0.15, (148, 36, 78)),
    (-0.20, 0.85, (218, 210, 192)), (0.26, 1.05, EMERALD),
]
for bx, by, bc in bolt_specs:
    cm.rod((bx, by - 0.26, 0.34), (bx, by + 0.26, 0.34), 0.075, PLAIN_T, bc, sides=8)
# Heavy birch-trimmed tabletop + green cutting mat with chalk waistcoat pattern
cm.box((-0.65, -2.00, 0.84), (0.65, 2.00, 0.89), WOOD_T, (232, 214, 186))
cm.face([(-0.59, -1.94, 0.892), (0.59, -1.94, 0.892), (0.59, 1.94, 0.892), (-0.59, 1.94, 0.892)],
        (0, 0, 1), CUTMAT_T, tile=1.2)
# Unrolled shimmering crimson sequin cloth + paper pattern on middle/north half
cm.box((-0.44, -0.45, 0.893), (0.42, 1.45, 0.904), G_SEQ_BOLT, (255, 255, 255), tile=0.7)
cm.rod((-0.44, 1.45, 0.97), (0.42, 1.45, 0.97), 0.068, G_SEQ_BOLT, (255, 255, 255), sides=8)
# Tailor's shears (two blades + handles), pincushion, bow-tie tray
cm.box((0.28, -0.82, 0.894), (0.32, -0.58, 0.906), STEEL, STEEL_COL)
cm.box((0.30, -0.90, 0.894), (0.38, -0.82, 0.906), STEEL, DARK_IRON)
cm.rod((-0.34, -0.78, 0.894), (-0.34, -0.78, 0.94), 0.042, PLAIN_T, CRIMSON, sides=8)
cm.box((-0.46, 0.05, 0.894), (-0.16, 0.42, 0.96), PLAIN_T, (222, 214, 194))
cm.box((-0.43, 0.08, 0.96), (-0.19, 0.39, 0.985), PLAIN_T, (28, 30, 34))
# Classic black cast-iron industrial sewing machine at south end (local y = -1.62)
cm.box((-0.26, -1.78, 0.892), (0.26, -1.46, 0.93), STEEL, (32, 34, 38))
cm.box((-0.24, -1.74, 0.93), (-0.10, -1.50, 1.24), STEEL, (32, 34, 38))
cm.box((-0.24, -1.70, 1.14), (0.22, -1.54, 1.24), STEEL, (32, 34, 38))
cm.box((0.12, -1.68, 1.00), (0.20, -1.56, 1.14), STEEL, STEEL_COL)
cm.rod((-0.26, -1.62, 1.19), (-0.31, -1.62, 1.19), 0.068, STEEL, STEEL_COL, sides=8)
cm.rod((-0.16, -1.62, 1.24), (-0.16, -1.62, 1.38), 0.032, PLAIN_T, GOLD, sides=8)
cm.rod((-0.02, -1.62, 1.24), (-0.02, -1.62, 1.36), 0.030, PLAIN_T, CRIMSON, sides=8)
cm.solid((-0.65, -2.00, 0.0), (0.65, 2.00, 0.89))
ct.occupies((-0.65, -2.00, 0.0), (0.65, 2.00, 1.40))
cm.make()

# Anti-fatigue dark rubber mat under tailor's chair & along east ironing row
mats = sets.Set(p, 'anti fatigue mats', (0, 0, 0), 270, 44)
mats.mesh.box((-1.55, -5.60, F), (-0.58, -2.35, F + 0.008), RUBBER_T, (48, 50, 52))
mats.mesh.box((-3.87, -6.10, F), (-2.57, -5.40, F + 0.008), RUBBER_T, (48, 50, 52))
mats.mesh.make()

# Tailor's chair (1721 est_chair1, front is +y -> facing 270 keeps +y pointing NORTH straight into sewing machine!)
prop(1721, -3.22, -5.82, 270, force_box=((-0.27, -0.27, 0), (0.27, 0.27, 0.90)))
# Tailor's stool (1716 round) tucked neatly east of cutting table
prop(1716, -2.14, -2.65, 270)

# --- EAST WALL PRESSING & STEAM-IRON ROW (boards run N-S flush under thread rack -> extra wide aisle!)
ironing_board('ironing board 1', X1 - 0.28, -4.85, 180, garment=(G_SHIRT_WHT, (255, 255, 255)), seed=50)
ironing_board('ironing board 2', X1 - 0.28, -3.00, 180, garment=(G_WAIST_RED, (255, 255, 255)), seed=51)
garment_steamer('garment steamer', X1 - 0.42, -1.45, 180, seed=52)
# Compact dark steel wastebasket tucked south of ironing row
waste_bin('waste bin', X1 - 0.34, -6.20)

# Thread cone & trim pegboard on east wall above the pressing stations
thr_s = sets.Set(p, 'thread rack', (X1 - 0.01, -3.90, F), 180, 53)
thr_s.mesh.box((-1.55, -0.06, 1.48), (1.55, 0.0, 2.34), STEEL, DARK_IRON)
thr_s.mesh.face([(-1.50, -0.066, 1.53), (1.50, -0.066, 1.53), (1.50, -0.066, 2.29), (-1.50, -0.066, 2.29)],
                (0, -1, 0), THREAD_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
thr_s.mesh.make()

# --- NORTH-EAST STAFF LOCKERS (7 tall weathered steel lockers + bench + shift roster + clock)
locker_bank('staff lockers', -2.15, Y1 - 0.01, 7, facing=270, open_idx=0, joke=True, seed=60)
bench('staff bench', -2.15, 0.08, 1.85, facing=270, seed=61)

# ---------------------------------------------------------------------------------------------------- signs & clock
def hang(x, y, z, facing, tex, w, h, name):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 70)
    s.mesh.face([(-w / 2, -0.02, z - F - h / 2), (w / 2, -0.02, z - F - h / 2),
                 (w / 2, -0.02, z - F + h / 2), (-w / 2, -0.02, z - F + h / 2)],
                (0, -1, 0), tex, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
    s.mesh.make()


hang(-4.55, PART_Y - 0.125, HATCH_Z1 + 0.34, 270, 'ul_hatch_sign', 2.20, 0.54, 'hatch')
hang(-2.60, PART_Y - 0.125, F + 1.62, 270, 'ul_rules', 0.58, 0.58, 'rules')
hang(-1.225, PART_Y - 0.125, STAFF_TOP + 0.30, 270, 'ul_staff_only', 0.88, 0.22, 'staff_only')
hang(X1 - 0.005, -0.35, F + 1.68, 180, 'ul_roster', 0.64, 0.64, 'roster')
hang(X1 - 0.005, -0.35, F + 2.48, 180, CLOCK_T, 0.52, 0.52, 'clock')

# ---------------------------------------------------------------------------------------------------- bright fluorescent tube lighting
# Signature cool bright fluorescent tubes matching "grey concrete and bright tubes"
sets.ceiling_lamps(p, (-5.80, -4.80, F), 270, C - F, rows=3, columns=2, spacing=(2.9, 3.6), style='tube', colour=(235, 246, 255), seed=80)
sets.ceiling_lamps(p, (-2.05, -4.80, F), 270, C - F, rows=3, columns=1, spacing=(2.6, 3.6), style='tube', colour=(235, 246, 255), seed=81)
sets.ceiling_lamps(p, (-4.15, -10.10, F), 270, C - F, rows=1, columns=2, spacing=(3.2, 2.2), style='tube', colour=(235, 246, 255), seed=82)

# ---------------------------------------------------------------------------------------------------- people: dealers coming & going for shifts
# Clerk (211 WFYCLOT) behind the hatch; dealers walk from behind east building corner onto driveway, through double doors, queue at hatch
CLERK = (-4.55, -7.05)
PAY = (-4.55, -8.55)
NODES = [
    (11.50, -23.00),    # 1: street sidewalk around east building corner
    (2.35, -23.00),     # 2: street sidewalk south of open driveway entrance
    (2.35, -17.00),     # 3: onto apron past low courtyard wall
    (-2.95, -14.80),    # 4: straight outside double glass doors
    (-2.95, -11.10),    # 5: inside lobby past doormat
    (-4.55, -9.60),     # 6: lobby center before hatch
    (-4.55, -8.55),     # 7: at dealer collection hatch (Pay)
    (-6.90, -9.80),     # 8: checking bow-tie rack / fitting mirror
    (-1.60, -10.45),    # 9: by lobby dealer lockers
]
LINKS = '1-2,2-3,3-4,4-5,5-6,6-7,6-8,5-9'
EXITS = [(11.50, -4.00), (12.80, -4.00)]
SPOTS = [(7, 90), (8, 180), (9, 0), (6, 90)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, GROUND - 0.3), *local(X1, Y1, C + 0.25))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.UniformsLV]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.UniformsLV]
Center=%s
Radius=50
PickRadius=35
Max=2
Interval=18,42
Clerk=211, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=7, %.0f
''' % (box, ANGLE % 360, node(-4.15, -6.00), *local(*CLERK, F + 1.0), turn(180), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(0))

# Working casino staff & tailor inside (171 male blackjack dealer, 172 female croupier, 214 waitress/tailor helper)
CROWD = [
    (171, (-7.12, -9.15), 0,   'COP_AMBIENT, Copbrowse_loop'),   # dealer checking fit in lobby mirror
    (172, (-2.10, -3.55), 90,  'COP_AMBIENT, Copbrowse_loop'),   # croupier checking fabric at cutting table
    (214, (-1.85, -5.00), 270, 'DEALER, DEALER_IDLE'),           # helper beside pressing station
]
p.ini += '\n[Crowd.UniformsLV]\nRadius=50\nCenter=%s\n' % node(-4.15, -5.50) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(-2.95, -15.50, GROUND + 0.4)
# Openings matched precisely to corporate3green_128 plane (y = -12.15) and aluminum mullions/transom bar
p.opening((DOOR_LX + 0.03, DOOR_Y - 0.025, F), (DOOR_RX - 0.03, Y0 + 0.015, DOOR_TOP - 0.03), axis=1)
p.opening((DOOR_LX + 0.03, DOOR_Y - 0.025, DOOR_TOP + 0.055), (DOOR_RX - 0.03, Y0 + 0.015, SF_TOP - 0.05), axis=1)
p.opening((SF_X0 + 0.05, DOOR_Y - 0.025, F + 0.04), (DOOR_LX - 0.05, Y0 + 0.015, SF_TOP - 0.05), axis=1)
p.opening((DOOR_RX + 0.05, DOOR_Y - 0.025, F + 0.04), (SF_X1 - 0.05, Y0 + 0.015, SF_TOP - 0.05), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front doors inside': (-2.95, -11.00),
    'dealer hatch': PAY,
    'behind hatch': CLERK,
    'bowtie display': (-7.00, -9.80),
    'lobby lockers': (-1.40, -10.55),
    'staff doorway': (-1.22, -7.85),
    'main aisle': (-4.55, -3.90),
    'rail 1 aisle': (-6.50, -6.70),
    'rail 2 aisle': (-6.50, -4.90),
    'rail 3 aisle': (-6.50, -3.00),
    'rail 4 aisle': (-6.50, -1.10),
    'back rail': (-6.00, 0.50),
    'cutting table': (-2.05, -3.40),
    'ironing row': (-1.85, -4.20),
    'staff lockers': (-2.15, -0.55),
}.items()}

EYES = [local(*q) for q in (
    (-2.95, -11.0, F + 1.65), (-4.55, -9.4, F + 1.65), (-6.80, -9.5, F + 1.65), (-1.65, -10.4, F + 1.65),
    (-1.22, -7.85, F + 1.65), (-4.55, -6.6, F + 1.65), (-4.55, -3.5, F + 1.65), (-4.55, -0.3, F + 1.65),
    (-1.90, -5.0, F + 1.65), (-1.90, -2.5, F + 1.65), (-2.15, -0.6, F + 1.65), (-6.50, -4.9, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-2.95, -28.0, GROUND + 2.0), (-2.95, -12.3, GROUND + 1.8), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-4.35, -5.40, 14.5), (-4.35, -5.38, F), (1280, 800), 56, cut=B.position[2] - 0.35)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-1.45, -11.40, F + 1.72), (-5.20, -7.60, F + 1.35), (1280, 800), 80)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-1.35, -7.30, F + 1.78), (-5.40, -1.60, F + 1.25), (1280, 800), 84)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    inside_3 = look((-4.50, -0.20, F + 1.75), (-1.35, -4.90, F + 1.20), (1280, 800), 80)
    inside_3.save(os.path.join(folder, 'inside_3.png'))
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
