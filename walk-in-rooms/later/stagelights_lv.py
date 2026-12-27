"""Desert Beam — stage lights and mirror ball rental store inside two joined red shipping containers of vgsfrates11 in Las Venturas.

Two lower-tier red freight containers on the open east apron of vgsfrates11 (x = 0..10, y = -7.49..2.51, z = -4.0..0.0) are joined into
one black-box showroom and repair shop (7.44 m deep x 9.62 m wide x 3.70 m high). No windows — a single grey steel personnel door cut
into the east face of the south container lets in one strip of Las Venturas desert daylight across the dark concrete floor.

Inside: matte black corrugated walls speckled with mirror-ball light dots, overhead steel pipe rigging rails carrying 36 hanging PAR-64
spotlights with coloured gel lenses, a giant spinning mirror ball surrounded by a constellation of smaller mirror balls in every size,
a low stepped mirror-ball display plinth, a 12-drawer coloured gel cabinet with ajar drawers and swatch sheets, a wall-mounted J-hook
cable rack loaded with coiled DMX/power cables, ATA flight cases (stacked, an open foam-lined case with spare cans, and a rolling
dimmer rack), a technician's workbench with a disassembled 1992 smoke machine in pieces, two tripod T-bar stands, and a flight-case
rental counter with a POS till, desk phone, and dry stagehand reminder ("RETURN CABLES COILED OR $5 PER KNOT").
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
import moving
import scene
import sets
import txd
from place import Place

p = Place('StageLightsLV', 'vgsfrates11', (1641, 1629), 102600, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of vgsfrates11 (axis-aligned, flat ground vgssairportland03 at local z = -4.000):
GROUND = -4.000
F = GROUND + 0.08          # -3.92: 8 cm above ground (clears >= 4 cm rule with steel threshold)
H = -0.22                  # 3.70 m clear interior height inside 4.0 m container stack
X0, X1 = 2.40, 9.84        # back wall & inner face of east container door wall (7.44 m deep)
Y0, Y1 = -7.30, 2.32       # south & north inner faces across the two red containers (9.62 m wide)
OUTER_X = 10.00            # painted east container door plane

# Single steel personnel door centered in the south red container (y = -7.49..-2.49, center -4.99):
DOOR_C = -4.99
DOOR_W = 0.95
DOOR_Y0, DOOR_Y1 = DOOR_C - DOOR_W / 2, DOOR_C + DOOR_W / 2   # -5.465 to -4.515
DOOR_H = 2.10
DOOR_TOP = F + DOOR_H                                          # -1.82
# Clear doorway opening narrowed slightly so 0.95 x 2.10 steel door leaf covers jambs by >= 3.2 cm on all 3 sides
OPEN_Y0, OPEN_Y1 = DOOR_Y0 + 0.032, DOOR_Y1 - 0.032            # -5.433 to -4.547 (0.886 m clear)
OPEN_TOP = DOOR_TOP - 0.032                                    # F + 2.068

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def noise_img(w, h, base, spread, seed, blur=0.5):
    rng = np.random.default_rng(seed)
    a = np.asarray(base, float) + rng.normal(0, spread, (h, w, 1))
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im


def make_wall_tex():
    """Matte charcoal-black corrugated steel with subtle vertical ribs and natural clustered mirror-ball light flecks."""
    rng = random.Random(201)
    a = np.zeros((256, 256, 3), dtype=float)
    a[:, :] = (20, 21, 25)
    for x in range(256):
        rib = math.sin(x * 2 * math.pi / 16.0)
        a[:, x] += rib * 5.8
    a += np.random.default_rng(202).normal(0, 1.8, (256, 256, 1))
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, 'RGBA')
    dot_cols = [
        (240, 246, 255), (168, 218, 255), (255, 224, 168), (236, 178, 218),
    ]
    # Sparse natural diagonal shimmer arcs like real pin-spot reflections from mirror balls
    for _ in range(3):
        bx, by = rng.randint(24, 220), rng.randint(24, 220)
        for k in range(6):
            cx = (bx + k * rng.randint(14, 28) + rng.randint(-6, 6)) % 248 + 4
            cy = (by + k * rng.randint(-8, 12) + rng.randint(-8, 8)) % 248 + 4
            col = rng.choice(dot_cols)
            r = 1 if rng.random() < 0.65 else 2
            d.ellipse((cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1), fill=(*col, 34))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(*col, rng.randint(120, 185)))
    return p.texture('sl_wall', img)


def make_ceil_tex():
    rng = random.Random(203)
    a = np.zeros((256, 256, 3), dtype=float)
    a[:, :] = (16, 17, 21)
    for y in range(256):
        a[y, :] += math.sin(y * 2 * math.pi / 32.0) * 4.2
    a += np.random.default_rng(204).normal(0, 1.5, (256, 256, 1))
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, 'RGBA')
    dot_cols = [(240, 246, 255), (168, 220, 255), (255, 224, 168)]
    for _ in range(14):
        cx, cy = rng.randint(8, 247), rng.randint(8, 247)
        col = rng.choice(dot_cols)
        d.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), fill=(*col, 36))
        d.ellipse((cx - 1, cy - 1, cx + 1, cy + 1), fill=(*col, rng.randint(115, 175)))
    return p.texture('sl_ceil', img)


def make_floor_tex():
    """Dark scuffed concrete/rubber floor with faint dust scuffs and a few tiny mirror-ball specks."""
    img = noise_img(256, 256, (34, 35, 39), 5.0, 205, 0.7)
    d = ImageDraw.Draw(img, 'RGBA')
    rng = random.Random(206)
    for _ in range(30):
        x, y = rng.randrange(20, 236), rng.randrange(20, 236)
        rx, ry = rng.randrange(8, 26), rng.randrange(6, 18)
        shade = rng.choice(((54, 52, 48, 28), (20, 20, 24, 36), (64, 62, 56, 20)))
        d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=shade)
    dot_cols = [(240, 246, 255), (176, 220, 255), (255, 224, 170)]
    for _ in range(10):
        cx, cy = rng.randint(8, 247), rng.randint(8, 247)
        col = rng.choice(dot_cols)
        d.ellipse((cx - 1, cy - 1, cx + 1, cy + 1), fill=(*col, rng.randint(90, 140)))
    return p.texture('sl_floor', img)


def make_mirror_tex():
    """Crisp mosaic of staggered silver/chrome mirror-ball tiles with colourful specular glints."""
    rng = random.Random(207)
    img = Image.new('RGB', (256, 128), (38, 42, 48))
    d = ImageDraw.Draw(img)
    glints = [
        (252, 254, 255), (204, 232, 255), (255, 236, 198),
        (255, 206, 236), (190, 244, 232), (168, 182, 198),
        (118, 130, 148), (82, 92, 108), (228, 232, 238),
    ]
    step = 8
    for row in range(128 // step):
        y0 = row * step
        off = 4 if row % 2 else 0
        for col in range(-1, 256 // step + 1):
            x0 = col * step + off
            r = rng.random()
            if r < 0.16:
                c = (252, 254, 255)
            elif r < 0.36:
                c = rng.choice(glints[:5])
            elif r < 0.72:
                c = rng.choice(glints[5:])
            else:
                v = rng.randint(135, 215)
                c = (v - 6, v, v + 8)
            d.rectangle((x0 + 1, y0 + 1, x0 + step - 1, y0 + step - 1), fill=c)
    return p.texture('sl_mirror', img)


def make_sunstrip_tex():
    """Opaque concrete floor texture carrying a warm Las Venturas daylight strip fading from the open steel doorway."""
    base = np.asarray(noise_img(256, 128, (34, 35, 39), 4.5, 205, 0.6), dtype=float)
    arr = np.zeros((128, 256, 3), dtype=float)
    sun = np.array((214, 194, 154), dtype=float)
    for x in range(256):
        u = x / 255.0  # 0 at door threshold, 1 further inside
        fade_x = max(0.0, 1.0 - (u ** 1.15))
        for y in range(128):
            v = abs(y - 63.5) / 63.5
            edge_y = 1.0 if v < 0.72 else max(0.0, 1.0 - (v - 0.72) / 0.28)
            k = fade_x * edge_y * 0.68
            arr[y, x] = base[y, x] * (1.0 - k) + sun * k
    return p.texture('sl_sunstrip', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)))


def make_case_tex():
    """Black pebbled ATA birch-laminate flight case skin."""
    img = noise_img(128, 128, (30, 32, 36), 6.0, 208, 0.35)
    d = ImageDraw.Draw(img, 'RGBA')
    rng = random.Random(209)
    for _ in range(18):
        x0, y0 = rng.randint(0, 120), rng.randint(0, 120)
        d.line((x0, y0, x0 + rng.randint(6, 22), y0 + rng.randint(-6, 6)), fill=(96, 100, 108, 45), width=1)
    return p.texture('sl_case', img)


def make_alu_tex():
    """Brushed aluminium hardware / rivets."""
    a = np.zeros((128, 128, 3), dtype=float)
    rng = np.random.default_rng(210)
    for y in range(128):
        a[y, :] = 186 + rng.normal(0, 8)
    a += rng.normal(0, 4, (128, 128, 1))
    return p.texture('sl_alu', Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), plain=True)


def make_bench_tex():
    """Scarred workshop plywood top with dark ESD repair mat area."""
    img = noise_img(256, 128, (132, 102, 72), 9.0, 211, 0.6)
    d = ImageDraw.Draw(img, 'RGBA')
    rng = random.Random(212)
    for _ in range(16):
        x, y = rng.randrange(10, 240), rng.randrange(10, 118)
        d.ellipse((x - 10, y - 6, x + 10, y + 6), fill=(48, 38, 30, 52))
    # Dark teal-slate rubber repair mat in center
    d.rectangle((72, 16, 184, 112), fill=(36, 52, 56, 235), outline=(120, 140, 142, 220), width=2)
    return p.texture('sl_bench', img)


def make_gel_front_tex():
    """Front of 12-drawer steel gel filter cabinet (4 cols x 3 rows or 2 cols x 6 rows — we draw 2 cols x 6 rows)."""
    img = Image.new('RGB', (512, 512), (24, 26, 30))
    d = ImageDraw.Draw(img)
    gels = [
        ('R-26  RED', (218, 42, 46)), ('B-74  BLUE', (38, 96, 224)),
        ('A-21  AMBER', (238, 148, 28)), ('G-88  GREEN', (38, 178, 86)),
        ('M-44  MAGENTA', (214, 48, 152)), ('C-62  CYAN', (38, 198, 218)),
        ('P-38  PURPLE', (126, 56, 208)), ('Y-15  GOLD', (242, 208, 44)),
        ('L-09  LAVENDER', (168, 128, 228)), ('O-25  ORANGE', (232, 92, 32)),
        ('CTB   COOL', (142, 192, 244)), ('CTO   WARM', (244, 184, 120)),
    ]
    cw, rh = 248, 82
    for idx, (label, col) in enumerate(gels):
        r, c = divmod(idx, 2)
        x0, y0 = 6 + c * 252, 8 + r * 84
        d.rectangle((x0, y0, x0 + cw, y0 + rh - 4), fill=(40, 43, 48), outline=(72, 76, 84), width=2)
        # Vivid coloured gel swatch strip on left
        d.rectangle((x0 + 8, y0 + 10, x0 + 62, y0 + rh - 14), fill=col, outline=(220, 224, 228), width=2)
        # Label card
        d.rectangle((x0 + 74, y0 + 14, x0 + cw - 12, y0 + 44), fill=(236, 232, 220))
        d.text((x0 + 80, y0 + 29), label, font=font(17, 'arialbd'), fill=(28, 30, 34), anchor='lm')
        # Brushed silver drawer pull bar
        d.rectangle((x0 + 96, y0 + 54, x0 + 178, y0 + 66), fill=(188, 192, 198), outline=(108, 112, 118), width=1)
    return p.texture('sl_gelcab', img)


def make_pegboard_tex():
    """Perforated dark workshop pegboard with tools silhouettes behind the smoke-machine workbench."""
    img = Image.new('RGB', (512, 256), (44, 46, 50))
    d = ImageDraw.Draw(img)
    for y in range(8, 256, 16):
        for x in range(8, 512, 16):
            d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(22, 23, 26))
    # Frame border
    d.rectangle((2, 2, 509, 253), outline=(92, 96, 102), width=5)
    # Wrenches row
    for i, h in enumerate((95, 82, 72, 62, 52)):
        wx = 56 + i * 28
        d.rectangle((wx - 4, 34, wx + 4, 34 + h), fill=(186, 192, 198))
        d.ellipse((wx - 10, 26, wx + 10, 44), fill=(186, 192, 198))
        d.ellipse((wx - 4, 24, wx + 4, 36), fill=(44, 46, 50))
    # Screwdrivers row (red, yellow, blue handles)
    for i, col in enumerate(((196, 46, 42), (232, 188, 42), (46, 106, 196), (196, 46, 42), (46, 158, 92))):
        sx = 228 + i * 28
        d.rectangle((sx - 7, 36, sx + 7, 78), fill=col)
        d.rectangle((sx - 2, 78, sx + 2, 138), fill=(196, 200, 206))
    # Pliers & wire cutters
    for i, col in enumerate(((212, 128, 36), (192, 46, 42))):
        px = 408 + i * 44
        d.polygon([(px - 10, 124), (px - 3, 72), (px + 3, 72), (px + 10, 124)], fill=col)
        d.polygon([(px - 7, 72), (px, 38), (px + 7, 72)], fill=(176, 180, 186))
    # Coiled solder / gaffer rolls hanging on lower pegs
    for rx, col, r in ((95, (192, 196, 200), 28), (168, (28, 30, 34), 30), (242, (232, 188, 46), 26)):
        d.ellipse((rx - r, 168, rx + r, 168 + 2 * r), fill=col, outline=(128, 132, 138), width=4)
        d.ellipse((rx - r // 2, 168 + r // 2, rx + r // 2, 168 + 3 * r // 2), fill=(44, 46, 50))
    # Small caution card pinned to right side
    d.rectangle((330, 158, 482, 224), fill=(238, 202, 52), outline=(28, 28, 30), width=3)
    d.text((406, 178), 'HOT NOZZLE', font=font(18, 'arialbd'), fill=(28, 26, 24), anchor='mm')
    d.text((406, 204), 'UNPLUG FIRST', font=font(16, 'arialbd'), fill=(168, 34, 28), anchor='mm')
    return p.texture('sl_pegboard', img)


def make_dimmer_tex():
    """Front panel of 1992 rolling DMX dimmer rack with sliders, breakers, and LEDs."""
    img = Image.new('RGB', (256, 512), (24, 26, 30))
    d = ImageDraw.Draw(img)
    d.rectangle((4, 4, 251, 507), outline=(146, 152, 160), width=4)
    d.rectangle((14, 16, 241, 56), fill=(18, 20, 24), outline=(88, 92, 98), width=2)
    d.text((128, 36), 'DMX-12  DIMMER RACK', font=font(17, 'arialbd'), fill=(242, 188, 72), anchor='mm')
    # Top row: 6 channel sliders + glowing LEDs
    for row in range(2):
        y0 = 76 + row * 190
        d.rectangle((16, y0, 239, y0 + 170), fill=(32, 34, 38), outline=(92, 96, 102), width=2)
        for ch in range(6):
            cx = 36 + ch * 36
            d.line((cx, y0 + 36, cx, y0 + 148), fill=(12, 12, 14), width=5)
            pos = y0 + 50 + ((ch * 23 + row * 41) % 78)
            d.rectangle((cx - 10, pos - 6, cx + 10, pos + 6), fill=(210, 214, 220), outline=(40, 42, 46))
            led_col = ((64, 242, 96), (246, 198, 52), (242, 68, 62))[(ch + row) % 3]
            d.ellipse((cx - 5, y0 + 14, cx + 5, y0 + 24), fill=led_col)
    # Bottom vent grille
    for gy in range(460, 496, 8):
        d.line((24, gy, 231, gy), fill=(64, 68, 74), width=3)
    return p.texture('sl_dimmer', img)


def make_sign(name, size, bg, lines, border=None, face='arialbd'):
    w, h = size
    img = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 32))
    for y, txt, tall, col in lines:
        s = int(tall * h)
        while s > 8 and d.textlength(txt, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), txt, font=font(s, face), fill=col, anchor='mm')
    return p.texture(name, img)


WALL_T = make_wall_tex()
CEIL_T = make_ceil_tex()
FLOOR_T = make_floor_tex()
SUN_T = make_sunstrip_tex()
MIRROR_T = make_mirror_tex()
CASE_T = make_case_tex()
ALU_T = make_alu_tex()
BENCH_T = make_bench_tex()
GELCAB_T = make_gel_front_tex()
PEG_T = make_pegboard_tex()
DIMMER_T = make_dimmer_tex()

AMBER = (244, 178, 62)
CREAM = (242, 238, 224)
INK = (24, 24, 28)
BLACK = (28, 30, 34)
DARK_GREY = (50, 54, 60)

EXT_SIGN_T = make_sign('sl_ext_sign', (512, 128), (22, 24, 28), [
    (0.38, 'DESERT BEAM', 0.44, AMBER),
    (0.76, 'STAGE LIGHTS & MIRROR BALLS', 0.16, CREAM),
], border=AMBER)

RATES_T = make_sign('sl_rates', (512, 256), (20, 22, 26), [
    (0.14, 'RENTAL RATES / DAY', 0.13, AMBER),
    (0.32, 'PAR-64 CAN  $8     TREE x4  $30', 0.085, CREAM),
    (0.47, 'MIRROR 12"  $12    20"      $25', 0.085, CREAM),
    (0.62, 'MIRROR 38"  $60    DMX 12ch $35', 0.085, CREAM),
    (0.77, 'SMOKE MACH  $30    GELS     $4', 0.085, CREAM),
    (0.90, 'LAS VENTURAS, NV  -  1992', 0.065, (158, 176, 196)),
], border=AMBER)

HOURS_T = make_sign('sl_hours', (256, 256), (22, 24, 28), [
    (0.20, 'OPEN', 0.24, AMBER),
    (0.45, 'MON - SAT  10 - 7', 0.11, CREAM),
    (0.62, 'SUN  BY CALL', 0.11, CREAM),
    (0.80, 'RING OR KNOCK', 0.095, (168, 206, 232)),
], border=CREAM)

KNOT_T = make_sign('sl_knot', (256, 128), (236, 226, 192), [
    (0.34, 'RETURN CABLES COILED', 0.19, INK),
    (0.68, 'OR $5 PER KNOT', 0.22, (168, 34, 28)),
], border=INK)

STENCIL_T = make_sign('sl_stencil', (256, 128), (30, 32, 36), [
    (0.38, 'DESERT BEAM', 0.34, (232, 232, 224)),
    (0.76, 'PAR-64  x6  LV', 0.22, AMBER),
], border=(186, 190, 196))

MIRROR_SIGN_T = make_sign('sl_mbsign', (256, 128), (24, 26, 30), [
    (0.38, 'MIRROR BALLS', 0.28, CREAM),
    (0.74, '8"  TO  38"  IN STOCK', 0.20, (176, 222, 252)),
], border=(176, 222, 252))

FOG_LABEL_T = make_sign('sl_foglbl', (256, 256), (232, 236, 238), [
    (0.24, 'CLEAR HAZE', 0.18, (28, 72, 128)),
    (0.50, 'FOG FLUID', 0.20, (186, 46, 38)),
    (0.76, '1 GALLON', 0.14, INK),
], border=(28, 72, 128))

# Solid colour swatches texture (via plain paint)
PAINT = p.texture('sl_paint', noise_img(64, 64, (240, 240, 240), 3.0, 213, 0.4), plain=True)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, tex, tile_sz, light=1.0, col=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), tex, col, tile_sz, light=light)


def wall_panel(axis, at, a0, a1, facing, holes=()):
    """Single continuous matte-black corrugated container wall from floor to ceiling."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, g0), pt(u0, g0)], normal, WALL_T, (255, 255, 255), 1.8)
            z = max(z, g1)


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


# Floor, doorway threshold extending cleanly inside the opening, and ceiling
flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 1.8)
flat(X1 - 0.005, OPEN_Y0, OUTER_X - 0.02, OPEN_Y1, F, True, ALU_T, 0.8, col=(148, 152, 158))
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 2.2, light=1.05)

# Outer floor collision slab under whole room + doorway threshold
m.solid((X0 - 0.10, Y0 - 0.10, F - 0.12), (OUTER_X - 0.02, Y1 + 0.10, F))

east_holes = [(OPEN_Y0, OPEN_Y1, F, OPEN_TOP)]
wall_panel(0, X1, Y0, Y1, -1, east_holes)
wall_panel(0, X0, Y0, Y1, 1)
wall_panel(1, Y0, X0, X1, 1)
wall_panel(1, Y1, X0, X1, -1)

solid_wall(0, X1, Y0, Y1, 1, east_holes)
solid_wall(0, X0, Y0, Y1, -1)
solid_wall(1, Y0, X0, X1, -1)
solid_wall(1, Y1, X0, X1, 1)

# Structural welded steel seam beam where the two red containers were joined (y = -2.49)
m.box((X0, -2.56, H - 0.18), (X1, -2.42, H), ALU_T, (64, 68, 74))
m.box((X0, -2.56, F), (X0 + 0.14, -2.42, H), ALU_T, (64, 68, 74))
m.box((X1 - 0.14, -2.56, F), (X1, -2.42, H), ALU_T, (64, 68, 74))

# Steel baseboard kick-trim along walls (dark gunmetal, avoiding doorway)
m.box((X0, Y0, F), (X0 + 0.02, Y1, F + 0.12), PAINT, (38, 40, 46))
m.box((X0, Y0, F), (X1, Y0 + 0.02, F + 0.12), PAINT, (38, 40, 46))
m.box((X0, Y1 - 0.02, F), (X1, Y1, F + 0.12), PAINT, (38, 40, 46))
m.box((X1 - 0.02, Y0, F), (X1, DOOR_Y0, F + 0.12), PAINT, (38, 40, 46))
m.box((X1 - 0.02, DOOR_Y1, F), (X1, Y1, F + 0.12), PAINT, (38, 40, 46))

# Soft oblique strip of Las Venturas daylight entering through the doorway (opaque texture, fades smoothly into concrete)
m.face([(X1 - 0.01, OPEN_Y0, F + 0.004), (X1 - 0.01, OPEN_Y1, F + 0.004),
        (X1 - 2.25, OPEN_Y1 + 0.25, F + 0.004), (X1 - 2.25, OPEN_Y0 + 0.25, F + 0.004)],
       (0, 0, 1), SUN_T, (255, 250, 232), uv=[(0, 0), (0, 1), (1, 1), (1, 0)], light=1.35)

# Clean steel doorframe jambs filling the exact gap between DOOR_HOLE cut and the narrow OPEN doorway
m.box((X1 + 0.01, DOOR_Y0 - 0.015, F - 0.06), (OUTER_X - 0.005, OPEN_Y0, DOOR_TOP + 0.015), ALU_T, (78, 82, 88), solid=True)
m.box((X1 + 0.01, OPEN_Y1, F - 0.06), (OUTER_X - 0.005, DOOR_Y1 + 0.015, DOOR_TOP + 0.015), ALU_T, (78, 82, 88), solid=True)
m.box((X1 + 0.01, DOOR_Y0 - 0.015, OPEN_TOP), (OUTER_X - 0.005, DOOR_Y1 + 0.015, DOOR_TOP + 0.015), ALU_T, (78, 82, 88), solid=True)
# Subtle steel ramp lip strictly outside doorway (10.03..10.28) so 8 cm step feels seamless with zero wall clip
m.face([(OUTER_X + 0.03, OPEN_Y0, F - 0.008), (OUTER_X + 0.03, OPEN_Y1, F - 0.008),
        (OUTER_X + 0.28, OPEN_Y1, GROUND + 0.012), (OUTER_X + 0.28, OPEN_Y0, GROUND + 0.012)],
       (0.25, 0, 1), ALU_T, (118, 122, 128), tile=0.5)
m.make()

# Steel personnel door in the south red container's east face (covers jambs by >= 3.2 cm on left, right & top!)
main_door = p.door('steel', (9.92, DOOR_Y0, F), 90)

# Exterior sign mounted cleanly outside the red container east doors (strictly outside x >= 10.005 so zero wall clip!)
_sw, _sh, _sd = 1.96, 0.58, 0.045
_sv = np.array([
    [_sd, -_sw / 2, DOOR_H + 0.14], [_sd, _sw / 2, DOOR_H + 0.14],
    [_sd, _sw / 2, DOOR_H + 0.14 + _sh], [_sd, -_sw / 2, DOOR_H + 0.14 + _sh],
    [0.005, -_sw / 2, DOOR_H + 0.14], [0.005, _sw / 2, DOOR_H + 0.14],
    [0.005, _sw / 2, DOOR_H + 0.14 + _sh], [0.005, -_sw / 2, DOOR_H + 0.14 + _sh],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [1, 1], [0, 1], [0, 0], [1, 0]], float)
_sn = np.array([[1, 0, 0]] * 4 + [[-1, 0, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('sl_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(ALU_T, (72, 76, 82, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (OUTER_X, DOOR_C, F))

# ---------------------------------------------------------------------------------------------------- cut vgsfrates11
ROOM = ((X0 - 0.02, Y0 - 0.02, GROUND + 0.005), (X1 + 0.02, Y1 + 0.02, H + 0.18))
DOOR_HOLE = ((X1 - 0.05, DOOR_Y0 - 0.01, GROUND + 0.005), (OUTER_X + 0.08, DOOR_Y1 + 0.01, DOOR_TOP + 0.01))
COL_DOOR = ((X1 - 0.05, DOOR_Y0 - 0.01, GROUND + 0.005), (OUTER_X + 0.18, DOOR_Y1 + 0.01, DOOR_TOP + 0.01))

parts = []
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    q = cut.part(q, *DOOR_HOLE, **p.in_building(B))
    parts.append(q)

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
solid = cut.collision(solid, *COL_DOOR, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- geometry helpers
def add_sphere(mesh, center, radius, tex=MIRROR_T, colour=(255, 255, 255), segs=12, rings=8, light=1.25):
    """UV-mapped sphere for mirror balls (staggered mirror mosaic wraps naturally)."""
    cx, cy, cz = center
    for i in range(rings):
        t0 = math.pi * i / rings
        t1 = math.pi * (i + 1) / rings
        z0, r0 = cz + radius * math.cos(t0), radius * math.sin(t0)
        z1, r1 = cz + radius * math.cos(t1), radius * math.sin(t1)
        v0, v1 = i / rings, (i + 1) / rings
        for j in range(segs):
            a0 = 2 * math.pi * j / segs
            a1 = 2 * math.pi * (j + 1) / segs
            u0, u1 = j / segs * 2.0, (j + 1) / segs * 2.0
            p00 = (cx + r0 * math.cos(a0), cy + r0 * math.sin(a0), z0)
            p10 = (cx + r0 * math.cos(a1), cy + r0 * math.sin(a1), z0)
            p11 = (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1), z1)
            p01 = (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0), z1)
            mid = np.mean([p00, p10, p11, p01], axis=0) - np.array([cx, cy, cz])
            nl = np.linalg.norm(mid)
            nrm = tuple(mid / nl) if nl > 1e-6 else (0, 0, 1)
            # Keep triangles non-degenerate near poles
            mesh.face([p00, p01, p11, p10], nrm, tex, colour, uv=[(u0, v0), (u0, v1), (u1, v1), (u1, v0)], light=light)


def add_par_can(mesh, mount, aim_vec, gel_col, scale=1.0):
    """Hanging black PAR-64 stage spotlight with yoke bracket, barrel, and glowing coloured gel lens."""
    mx, my, mz = mount
    v = np.array(aim_vec, float)
    v /= max(np.linalg.norm(v), 1e-6)
    # Build orthonormal basis (f=forward aim, r=right, u=up)
    up_ref = np.array([0, 0, 1.0]) if abs(v[2]) < 0.92 else np.array([1.0, 0, 0])
    r = np.cross(v, up_ref)
    r /= max(np.linalg.norm(r), 1e-6)
    u = np.cross(r, v)

    center = np.array([mx, my, mz - 0.14 * scale])
    # Clamp + vertical yoke drop from pipe
    mesh.rod((mx, my, mz + 0.02), (mx, my, mz - 0.04 * scale), 0.024 * scale, ALU_T, (150, 156, 164), sides=4, caps=False)
    mesh.rod((mx, my, mz - 0.03 * scale), tuple(center + r * 0.11 * scale), 0.011 * scale, PAINT, (32, 34, 38), sides=4, caps=False)
    mesh.rod((mx, my, mz - 0.03 * scale), tuple(center - r * 0.11 * scale), 0.011 * scale, PAINT, (32, 34, 38), sides=4, caps=False)

    back = center - v * (0.14 * scale)
    front = center + v * (0.16 * scale)
    mesh.rod(tuple(back), tuple(front), 0.088 * scale, PAINT, (24, 26, 30), sides=6, end_radius=0.102 * scale)
    # Glowing gel lens slightly recessed on the front rim
    lens_a = front + v * (0.004 * scale)
    pts = []
    for k in range(6):
        ang = 2 * math.pi * k / 6
        pts.append(tuple(lens_a + (r * math.cos(ang) + u * math.sin(ang)) * (0.086 * scale)))
    mesh.face(pts, tuple(v), PAINT, gel_col, light=2.0)


def add_cable_coil(mesh, cx, cy, cz, axis='y', radius=0.17, thick=0.026, col=(32, 34, 38), tag_col=(228, 178, 42)):
    """Low-poly hanging coil of black DMX/power cable with a coloured velcro tie strip."""
    segs = 7
    for i in range(segs):
        a0 = 2 * math.pi * i / segs
        a1 = 2 * math.pi * (i + 1) / segs
        if axis == 'y':
            p0 = (cx + radius * math.cos(a0), cy, cz + radius * math.sin(a0))
            p1 = (cx + radius * math.cos(a1), cy, cz + radius * math.sin(a1))
        else:
            p0 = (cx + radius * math.cos(a0), cy + radius * math.sin(a0), cz)
            p1 = (cx + radius * math.cos(a1), cy + radius * math.sin(a1), cz)
        c = tag_col if i == 2 else col
        mesh.rod(p0, p1, thick, PAINT, c, sides=4, caps=False)


def add_flight_case(mesh, x0, y0, x1, y1, z0, z1, label=None, label_side='x', label_dir=1, open_top=False):
    """Detailed ATA road/flight case with black laminate body, aluminium angle trim, ball corners & optional stencil."""
    mesh.box((x0, y0, z0), (x1, y1, z1), CASE_T, (255, 255, 255))
    t = 0.028
    # Aluminium edge rails (vertical corners + top/bottom bands)
    for ex in (x0, x1 - t):
        for ey in (y0, y1 - t):
            mesh.box((ex, ey, z0), (ex + t, ey + t, z1), ALU_T, (214, 218, 224))
    for ez in (z0, z1 - t):
        mesh.box((x0, y0, ez), (x1, y0 + t, ez + t), ALU_T, (214, 218, 224))
        mesh.box((x0, y1 - t, ez), (x1, y1, ez + t), ALU_T, (214, 218, 224))
        mesh.box((x0, y0, ez), (x0 + t, y1, ez + t), ALU_T, (214, 218, 224))
        mesh.box((x1 - t, y0, ez), (x1, y1, ez + t), ALU_T, (214, 218, 224))
    if not open_top:
        # Mid lid split line + latch plates
        mz = z1 - min(0.14, (z1 - z0) * 0.25)
        mesh.box((x0 - 0.004, y0, mz - 0.012), (x1 + 0.004, y1, mz + 0.012), ALU_T, (186, 190, 196))
        mesh.box((x1 - 0.008, (y0 + y1) / 2 - 0.06, mz - 0.05), (x1 + 0.016, (y0 + y1) / 2 + 0.06, mz + 0.05), ALU_T, (226, 230, 236))
    if label:
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        lz0, lz1 = z0 + (z1 - z0) * 0.36, z0 + (z1 - z0) * 0.68
        if label_side == 'x':
            px = (x1 + 0.012) if label_dir > 0 else (x0 - 0.012)
            half = min(0.32, (y1 - y0) * 0.34)
            q = [(px, my - half, lz0), (px, my + half, lz0), (px, my + half, lz1), (px, my - half, lz1)]
            if label_dir < 0:
                q = [q[1], q[0], q[3], q[2]]
            mesh.face(q, (label_dir, 0, 0), label, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
        else:
            py = (y1 + 0.012) if label_dir > 0 else (y0 - 0.012)
            half = min(0.32, (x1 - x0) * 0.34)
            q = [(mx + half, py, lz0), (mx - half, py, lz0), (mx - half, py, lz1), (mx + half, py, lz1)]
            if label_dir < 0:
                q = [q[1], q[0], q[3], q[2]]
            mesh.face(q, (0, label_dir, 0), label, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])


# ---------------------------------------------------------------------------------------------------- overhead rigging pipes & 36 spotlights
rig = sets.Set(p, 'overhead rigging', (0, 0, 0), 270, 10)
rm = rig.mesh

TRUSS_Z = F + 3.06
TRUSS_XS = (4.20, 6.10, 8.00)
for tx in TRUSS_XS:
    # Lower and upper chord steel pipes forming slim truss rails
    rm.rod((tx, -6.55, TRUSS_Z), (tx, 1.65, TRUSS_Z), 0.032, ALU_T, (164, 170, 178), sides=4, caps=False)
    rm.rod((tx, -6.55, TRUSS_Z + 0.24), (tx, 1.65, TRUSS_Z + 0.24), 0.024, ALU_T, (124, 130, 138), sides=4, caps=False)
    for ty in np.linspace(-6.35, 1.45, 5):
        rm.rod((tx, float(ty), TRUSS_Z + 0.24), (tx, float(ty), H), 0.018, PAINT, (58, 62, 68), sides=4, caps=False)
        rm.rod((tx, float(ty), TRUSS_Z), (tx, float(ty), TRUSS_Z + 0.24), 0.016, ALU_T, (112, 118, 126), sides=4, caps=False)
# Cross pipes linking the 3 rails
for ty in (-5.60, -3.40, -1.20, 0.90):
    rm.rod((TRUSS_XS[0], ty, TRUSS_Z + 0.06), (TRUSS_XS[-1], ty, TRUSS_Z + 0.06), 0.026, ALU_T, (132, 138, 146), sides=4, caps=False)

# 36 glowing coloured PAR-64 spotlights across the 3 rigging rails aimed toward mirror balls & floor
GEL_COLOURS = [
    (255, 152, 42),   # amber
    (62, 132, 255),   # cobalt blue
    (248, 56, 68),    # ruby red
    (62, 232, 118),   # emerald green
    (248, 72, 186),   # magenta
    (68, 228, 248),   # cyan
    (168, 86, 252),   # violet
    (255, 232, 152),  # warm tungsten
]
rng_par = random.Random(301)
for ti, tx in enumerate(TRUSS_XS):
    ys = np.linspace(-6.20, 1.30, 12)
    for yi, ty in enumerate(ys):
        col = GEL_COLOURS[(ti * 3 + yi) % len(GEL_COLOURS)]
        # Aim toward the hero mirror ball cluster or angled dramatically downward
        if rng_par.random() < 0.60:
            aim = (6.10 - tx + rng_par.uniform(-0.8, 0.8), -1.65 - float(ty) + rng_par.uniform(-0.8, 0.8), -1.45)
        else:
            aim = (rng_par.uniform(-0.6, 0.6), rng_par.uniform(-0.6, 0.6), -1.2)
        add_par_can(rm, (tx, float(ty), TRUSS_Z - 0.02), aim, col, scale=0.95 + (yi % 2) * 0.08)

# Satellite hanging mirror balls in all sizes (spaced cleanly so none eclipse the hero ball!)
HANGING_BALLS = [
    (5.10, -3.25, F + 2.48, 0.26),
    (7.35, -0.35, F + 2.52, 0.24),
    (5.15, -0.10, F + 2.38, 0.21),
    (7.30, -3.15, F + 2.44, 0.19),
    (4.30, -1.75, F + 2.58, 0.16),
    (7.90, -1.70, F + 2.55, 0.15),
    (5.25, -4.65, F + 2.54, 0.20),
    (6.05, 0.65, F + 2.60, 0.14),
]
for bx, by, bz, br in HANGING_BALLS:
    rm.rod((bx, by, bz + br), (bx, by, TRUSS_Z + 0.06), 0.011, ALU_T, (186, 192, 198), sides=4, caps=False)
    add_sphere(rm, (bx, by, bz), br, segs=10, rings=6, light=1.35)

# Rotator motor housing above the giant spinning hero mirror ball
HERO_BALL_AT = (6.10, -1.65, F + 2.26)
rm.rod((HERO_BALL_AT[0], HERO_BALL_AT[1], TRUSS_Z - 0.06), (HERO_BALL_AT[0], HERO_BALL_AT[1], TRUSS_Z + 0.08), 0.085, PAINT, (42, 44, 48), sides=8)
rm.rod((HERO_BALL_AT[0], HERO_BALL_AT[1], HERO_BALL_AT[2] + 0.44), (HERO_BALL_AT[0], HERO_BALL_AT[1], TRUSS_Z - 0.06), 0.016, ALU_T, (200, 206, 214), sides=6)
rm.make()

# Giant hero spinning mirror ball (0.90 m diameter!) as its own model using moving.turn
def _make_ball_part(radius, tex=MIRROR_T, segs=16, rings=10, light=1.45):
    vs, uvs, ns, ts = [], [], [], []
    for i in range(rings):
        t0, t1 = math.pi * i / rings, math.pi * (i + 1) / rings
        z0, r0 = radius * math.cos(t0), radius * math.sin(t0)
        z1, r1 = radius * math.cos(t1), radius * math.sin(t1)
        v0, v1 = i / rings, (i + 1) / rings
        for j in range(segs):
            a0, a1 = 2 * math.pi * j / segs, 2 * math.pi * (j + 1) / segs
            u0, u1 = j / segs * 2.0, (j + 1) / segs * 2.0
            pts = [
                (r0 * math.cos(a0), r0 * math.sin(a0), z0),
                (r1 * math.cos(a0), r1 * math.sin(a0), z1),
                (r1 * math.cos(a1), r1 * math.sin(a1), z1),
                (r0 * math.cos(a1), r0 * math.sin(a1), z0),
            ]
            base = len(vs)
            vs.extend(pts)
            uvs.extend([(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
            for q in pts:
                nl = math.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2) or 1.0
                ns.append((q[0] / nl, q[1] / nl, q[2] / nl))
            ts.extend([(base, base + 1, base + 2), (base, base + 2, base + 3)])
    v_arr = np.array(vs, float)
    t_arr = np.array(ts, int)
    m_arr = np.zeros(len(ts), int)
    cval = min(255, int(215 * light))
    day = np.full((len(vs), 4), (cval, cval, cval, 255), np.uint8)
    mats = [dff.material(tex, (255, 255, 255, 255), (1.0, 0.0, 1.0))]
    return dff.Part(v_arr, t_arr, m_arr, mats, np.array(uvs, float), np.array(ns, float), day, day)

hero_ball = p.make([_make_ball_part(0.45)], HERO_BALL_AT, name='sl_heroball')
moving.turn(p, hero_ball, 'z', 24, hours=(0, 24))

# ---------------------------------------------------------------------------------------------------- showroom mirror-ball display plinth
# Low stepped black plinth centered below the mirror-ball cluster (clear aisles > 1.2 m all around!)
plinth = sets.Set(p, 'mirror plinth', (6.10, -1.65, F), 270, 12)
pm = plinth.mesh
pm.box((-0.78, -0.48, 0.0), (0.78, 0.48, 0.52), CASE_T, (255, 255, 255))
pm.box((-0.80, -0.50, 0.49), (0.80, 0.50, 0.54), ALU_T, (176, 182, 190))
pm.box((-0.44, -0.34, 0.54), (0.44, 0.34, 0.78), CASE_T, (255, 255, 255))
pm.box((-0.46, -0.36, 0.75), (0.46, 0.36, 0.79), ALU_T, (176, 182, 190))
# Five tabletop mirror balls in stepped sizes on the plinth
for dx, dy, z_base, r in (
    (0.0, 0.0, 0.79, 0.22),
    (-0.29, -0.15, 0.79, 0.11),
    (0.28, 0.14, 0.79, 0.10),
    (-0.59, 0.08, 0.54, 0.14),
    (0.58, -0.08, 0.54, 0.16),
):
    pm.rod((dx, dy, z_base), (dx, dy, z_base + 0.025), r * 0.58, PAINT, (42, 46, 52), sides=6)
    add_sphere(pm, (dx, dy, z_base + 0.025 + r), r, segs=10, rings=6, light=1.35)
# Label card on the front (-y = south) face facing people entering from the door
pm.face([(-0.34, -0.505, 0.16), (0.34, -0.505, 0.16), (0.34, -0.505, 0.42), (-0.34, -0.505, 0.42)],
        (0, -1, 0), MIRROR_SIGN_T, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
pm.solid((-0.80, -0.50, 0.0), (0.80, 0.50, 1.25))
plinth.occupies((-0.80, -0.50, 0.0), (0.80, 0.50, 1.25))
pm.make()

# ---------------------------------------------------------------------------------------------------- two floor tripod T-bar stands
def tripod_stand(name, x, y, yaw=0.0, seed=14):
    s = sets.Set(p, name, (x, y, F), yaw, seed)
    tm = s.mesh
    # Tripod legs splayed cleanly on the floor (radius 0.34 m)
    for k in range(3):
        a = k * 2 * math.pi / 3.0 + 0.3
        tm.rod((0.34 * math.cos(a), 0.34 * math.sin(a), 0.0), (0, 0, 0.46), 0.018, PAINT, (48, 52, 58), sides=5)
    tm.rod((0, 0, 0.18), (0, 0, 2.15), 0.022, ALU_T, (132, 138, 146), sides=6)
    tm.rod((-0.58, 0, 2.12), (0.58, 0, 2.12), 0.020, ALU_T, (164, 170, 178), sides=6)
    for i, lx in enumerate((-0.44, -0.15, 0.15, 0.44)):
        col = GEL_COLOURS[(seed + i * 2) % len(GEL_COLOURS)]
        add_par_can(tm, (lx, 0, 2.10), (0.15 * (i - 1.5), -0.85, -0.55), col, scale=0.82)
    tm.solid((-0.34, -0.34, 0.0), (0.34, 0.34, 2.20))
    s.occupies((-0.38, -0.38, 0.0), (0.38, 0.38, 2.25))
    tm.make()

tripod_stand('tripod east', 8.95, -2.55, yaw=200, seed=14)
tripod_stand('tripod north', 5.05, 1.48, yaw=270, seed=15)

# ---------------------------------------------------------------------------------------------------- south wall: flight cases, dimmer rack & cable rack
cases = sets.Set(p, 'flight cases', (0, 0, 0), 270, 16)
cm = cases.mesh

# 1. Stacked ATA road cases in south-east corner (well clear of door swing!)
add_flight_case(cm, 8.92, -7.22, 9.76, -6.26, F, F + 0.62, label=STENCIL_T, label_side='y', label_dir=1)
add_flight_case(cm, 9.00, -7.16, 9.72, -6.34, F + 0.62, F + 1.14, label=STENCIL_T, label_side='x', label_dir=-1)
cm.solid((8.92, -7.22, F), (9.76, -6.26, F + 1.14))

# 2. Upright rolling DMX-12 dimmer rack case against south wall (x = 4.55..5.25)
add_flight_case(cm, 4.55, -7.22, 5.25, -6.58, F + 0.08, F + 1.56)
for cx in (4.63, 5.17):
    for cy in (-7.14, -6.66):
        cm.rod((cx, cy, F), (cx, cy, F + 0.08), 0.04, PAINT, (28, 30, 34), sides=6)
# Illuminated front dimmer panel facing +y north into the room (UV flipped horizontally so text reads left-to-right!)
cm.face([(4.60, -6.575, F + 0.14), (5.20, -6.575, F + 0.14),
         (5.20, -6.575, F + 1.50), (4.60, -6.575, F + 1.50)],
        (0, 1, 0), DIMMER_T, (255, 255, 255), uv=[(1, 1), (0, 1), (0, 0), (1, 0)], light=1.35)
cm.solid((4.55, -7.22, F), (5.25, -6.57, F + 1.56))

# 3. Open foam-lined ATA flight case showing spare PAR cans & small mirror ball (x = 2.95..4.15, y = -7.18..-6.40)
add_flight_case(cm, 2.95, -7.18, 4.15, -6.42, F, F + 0.44, open_top=True)
# Dark grey foam interior lining
cm.box((3.00, -7.13, F + 0.36), (4.10, -6.47, F + 0.45), PAINT, (36, 38, 44))
# Propped-open lid leaning against south wall
cm.box((2.95, -7.21, F + 0.44), (4.15, -7.12, F + 1.12), CASE_T, (255, 255, 255))
cm.face([(3.01, -7.115, F + 0.50), (4.09, -7.115, F + 0.50),
         (4.09, -7.115, F + 1.06), (3.01, -7.115, F + 1.06)],
        (0, 1, 0), PAINT, (42, 44, 50))
# Spare black PAR cans + small mirror ball nestled in the foam tray
for sx in (3.20, 3.48):
    cm.rod((sx, -6.80, F + 0.46), (sx, -6.80, F + 0.60), 0.088, PAINT, (28, 30, 34), sides=7)
    cm.rod((sx, -6.80, F + 0.60), (sx, -6.80, F + 0.615), 0.072, PAINT, (244, 178, 62), sides=7)
add_sphere(cm, (3.86, -6.80, F + 0.56), 0.13, segs=9, rings=6, light=1.35)
cm.solid((2.95, -7.21, F), (4.15, -6.42, F + 1.12))

# 4. Wall-mounted steel J-hook cable rack with 18+ thick coils of DMX/power cable (x = 5.55..8.55, south wall)
for rz in (F + 1.18, F + 1.82):
    cm.box((5.50, -7.28, rz - 0.04), (8.60, -7.21, rz + 0.04), ALU_T, (132, 138, 146))
TAG_COLS = [(232, 186, 42), (218, 52, 48), (48, 118, 224), (52, 188, 92)]
for ri, rz in enumerate((F + 1.00, F + 1.64)):
    for ci in range(9):
        cx = 5.72 + ci * 0.34
        # Steel J-hook protruding from rack
        cm.rod((cx, -7.26, rz + 0.18), (cx, -7.06, rz + 0.18), 0.012, ALU_T, (186, 192, 198), sides=5)
        # Double layered thick cable coil hanging from hook
        add_cable_coil(cm, cx, -7.12, rz, axis='y', radius=0.145 + (ci % 2) * 0.025,
                       thick=0.024, col=(30, 32, 36), tag_col=TAG_COLS[(ci + ri) % 4])
        if ci % 2 == 0:
            add_cable_coil(cm, cx, -7.06, rz - 0.01, axis='y', radius=0.135,
                           thick=0.022, col=(38, 40, 46), tag_col=TAG_COLS[(ci + 2) % 4])

# Milk crates & coiled thick snake cables stacked neatly on floor beneath the cable rack
for mx, col in ((5.85, (42, 62, 112)), (6.55, (38, 40, 44)), (7.25, (148, 44, 42))):
    cm.box((mx - 0.24, -7.18, F), (mx + 0.24, -6.70, F + 0.34), PAINT, col)
    cm.box((mx - 0.20, -7.14, F + 0.32), (mx + 0.20, -6.74, F + 0.35), PAINT, (26, 28, 32))
    add_cable_coil(cm, mx, -6.94, F + 0.38, axis='z', radius=0.16, thick=0.026, tag_col=TAG_COLS[int(mx) % 4])
add_cable_coil(cm, 8.15, -6.90, F + 0.03, axis='z', radius=0.22, thick=0.032, tag_col=(232, 186, 42))
add_cable_coil(cm, 8.15, -6.90, F + 0.09, axis='z', radius=0.20, thick=0.028, tag_col=(218, 52, 48))
cm.solid((5.55, -7.24, F), (8.55, -6.68, F + 0.44))
cm.make()

# ---------------------------------------------------------------------------------------------------- back wall (west): gel drawer cabinet & smoke-machine workbench
# 1. Tall steel 12-drawer Coloured Gel Cabinet (against west wall X0, body extends INTO room: local y = -0.56..0.0!)
gel = sets.Set(p, 'gel cabinet', (X0, -4.80, F), 0, 20)
gm = gel.mesh
gm.box((-0.88, -0.56, 0.0), (0.88, -0.02, 1.56), PAINT, (32, 34, 40))
gm.box((-0.90, -0.58, 1.54), (0.90, 0.0, 1.59), ALU_T, (132, 138, 146))
# Crisp 12-drawer painted face looking east into the room (-y!)
gm.face([(-0.84, -0.565, 0.08), (0.84, -0.565, 0.08), (0.84, -0.565, 1.50), (-0.84, -0.565, 1.50)],
        (0, -1, 0), GELCAB_T, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
# Three drawers slightly pulled open showing bright translucent coloured gel sheets inside!
for lx, lz, col in (
    (-0.42, 1.24, (226, 46, 52)),     # R-26 Red
    (0.42, 0.78, (238, 152, 28)),     # A-21 Amber
    (-0.42, 0.34, (42, 204, 224)),    # C-62 Cyan
):
    gm.box((lx - 0.39, -0.82, lz - 0.09), (lx + 0.39, -0.56, lz + 0.06), PAINT, (42, 46, 52))
    gm.box((lx - 0.35, -0.78, lz + 0.06), (lx + 0.35, -0.58, lz + 0.072), PAINT, col, light=1.7)
# Sample coloured gel sheets fanned out on top of the cabinet
for i, col in enumerate(((218, 42, 46), (38, 96, 224), (242, 208, 44), (38, 178, 86), (214, 48, 152), (38, 198, 218))):
    ox = -0.58 + i * 0.16
    gm.box((ox, -0.44, 1.59 + i * 0.008), (ox + 0.28, -0.14, 1.60 + i * 0.008), PAINT, col, light=1.6)
# Hanging backlit colour gel swatch rack mounted on the interior face of the west wall above the cabinet!
gm.box((-0.82, -0.10, 2.48), (0.82, -0.02, 2.54), ALU_T, (158, 164, 172))
for i, col in enumerate(((226, 48, 52), (242, 152, 32), (242, 212, 52), (46, 188, 96), (42, 198, 224), (48, 102, 232), (146, 62, 220), (222, 54, 158))):
    ox = -0.72 + i * 0.205
    gm.box((ox - 0.08, -0.09, 1.88), (ox + 0.08, -0.07, 2.46), PAINT, col, light=1.65)
gm.solid((-0.90, -0.82, 0.0), (0.90, 0.0, 1.60))
gel.occupies((-0.90, -0.82, 0.0), (0.90, 0.0, 2.55))
gm.make()

# 2. Technician's Repair Workbench with a SMOKE MACHINE IN PIECES (against west wall X0, extends INTO room: local y = -0.78..0.0!)
wb = sets.Set(p, 'repair workbench', (X0, -0.70, F), 0, 21)
wm = wb.mesh
# Heavy steel leg frame + lower shelf + scarred plywood top with ESD mat
for lx in (-1.38, 0.0, 1.38):
    for ly in (-0.74, -0.06):
        wm.box((lx - 0.03, ly - 0.03, 0.0), (lx + 0.03, ly + 0.03, 0.87), PAINT, (44, 48, 54))
wm.box((-1.42, -0.74, 0.22), (1.42, -0.04, 0.26), PAINT, (48, 52, 58))
wm.box((-1.48, -0.78, 0.87), (1.48, 0.0, 0.91), BENCH_T, (255, 255, 255), fit=True)
# Cardboard spare bulb boxes & coiled spare cord on lower shelf
for bx, col in ((-0.92, (164, 134, 96)), (-0.42, (148, 122, 86)), (0.58, (172, 142, 102))):
    wm.box((bx - 0.20, -0.64, 0.26), (bx + 0.20, -0.20, 0.54), PAINT, col)
add_cable_coil(wm, 1.12, -0.40, 0.30, axis='z', radius=0.17, thick=0.024)

# --- DISASSEMBLED SMOKE MACHINE ("HAZE-O-MATIC") in the middle of the bench (z = 0.91) ---
# Open black steel lower chassis shell
wm.box((-0.34, -0.56, 0.91), (0.30, -0.16, 0.94), PAINT, (36, 38, 44))      # bottom tray
wm.box((-0.34, -0.20, 0.94), (0.30, -0.16, 1.10), PAINT, (36, 38, 44))      # back panel
wm.box((-0.34, -0.56, 0.94), (-0.31, -0.16, 1.10), PAINT, (36, 38, 44))     # left side
wm.box((0.27, -0.56, 0.94), (0.30, -0.16, 1.10), PAINT, (36, 38, 44))       # right side
# Exposed cast-aluminium heater block + nozzle sticking out the side
wm.box((-0.18, -0.46, 0.94), (0.14, -0.26, 1.07), ALU_T, (206, 212, 220))
wm.rod((0.14, -0.36, 1.01), (0.38, -0.36, 1.01), 0.024, ALU_T, (206, 172, 92), sides=6)  # brass nozzle
# Coiled copper fluid tube running from heater to rear pump block
wm.rod((-0.18, -0.36, 1.02), (-0.28, -0.36, 1.02), 0.012, PAINT, (212, 128, 68), sides=4)
wm.box((-0.30, -0.44, 0.94), (-0.22, -0.28, 1.02), PAINT, (64, 72, 82))     # fluid pump
# Removed top lid propped cleanly beside the chassis to the left
wm.box((-0.82, -0.44, 0.91), (-0.42, -0.12, 0.94), PAINT, (42, 46, 54))
wm.box((-0.78, -0.40, 0.94), (-0.46, -0.16, 1.08), PAINT, (42, 46, 54))
wm.box((-0.74, -0.38, 1.08), (-0.50, -0.18, 1.10), PAINT, (186, 52, 42))    # red vent grille stripe
# Removed green PCB circuit board lying flat on ESD mat + red/yellow loose wires
wm.box((-0.16, -0.74, 0.912), (0.16, -0.60, 0.924), PAINT, (44, 132, 72))
for rx in (-0.10, -0.02, 0.06, 0.11):
    wm.box((rx - 0.018, -0.70, 0.924), (rx + 0.018, -0.64, 0.955), PAINT, (38, 42, 48))  # capacitors/relays
wm.rod((0.14, -0.64, 0.93), (0.24, -0.48, 0.98), 0.008, PAINT, (224, 46, 42), sides=4, caps=False)
wm.rod((0.06, -0.62, 0.93), (0.12, -0.44, 0.99), 0.008, PAINT, (242, 206, 46), sides=4, caps=False)
# White translucent gallon FOG FLUID jug + label right side of smoke machine
wm.box((0.52, -0.44, 0.91), (0.72, -0.22, 1.21), PAINT, (228, 232, 236))
wm.rod((0.62, -0.33, 1.21), (0.62, -0.33, 1.26), 0.032, PAINT, (44, 96, 186), sides=6)
wm.face([(0.52, -0.444, 0.96), (0.72, -0.444, 0.96), (0.72, -0.444, 1.15), (0.52, -0.444, 1.15)],
        (0, -1, 0), FOG_LABEL_T, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
# Silver gaffer tape roll, yellow multimeter, black wired remote & screwdrivers
wm.rod((0.92, -0.54, 0.91), (0.92, -0.54, 0.965), 0.068, ALU_T, (186, 190, 196), sides=8)
wm.box((0.96, -0.38, 0.91), (1.08, -0.20, 0.955), PAINT, (238, 196, 42))    # multimeter
wm.box((0.36, -0.70, 0.91), (0.50, -0.60, 0.955), PAINT, (32, 34, 38))      # wired remote
wm.rod((0.38, -0.66, 0.955), (0.38, -0.66, 0.972), 0.015, PAINT, (226, 48, 42), sides=6)  # red fog button
wm.rod((-0.86, -0.64, 0.925), (-0.64, -0.66, 0.925), 0.014, PAINT, (212, 46, 42), sides=4)  # screwdriver

# Wall-mounted tool pegboard above the workbench (on interior face of west wall!)
wm.box((-1.26, -0.09, 1.24), (1.26, -0.02, 2.26), PAINT, (42, 44, 48))
wm.face([(-1.24, -0.096, 1.26), (1.24, -0.096, 1.26), (1.24, -0.096, 2.24), (-1.24, -0.096, 2.24)],
        (0, -1, 0), PEG_T, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
# Warm task shop lamp suspended above the disassembled smoke machine
wm.rod((0.0, -0.38, 2.38), (0.0, -0.38, H - F), 0.014, ALU_T, (112, 118, 126), sides=4, caps=False)
wm.rod((0.0, -0.38, 2.22), (0.0, -0.38, 2.38), 0.24, PAINT, (48, 86, 56), sides=8, end_radius=0.05)
wm.rod((0.0, -0.38, 2.21), (0.0, -0.38, 2.23), 0.11, PAINT, (255, 240, 198), sides=6)
wm.face([(0.0 + 0.10 * math.cos(k * math.pi / 3), -0.38 + 0.10 * math.sin(k * math.pi / 3), 2.208) for k in range(6)],
        (0, 0, -1), PAINT, (255, 244, 206), light=2.0)

wm.solid((-1.48, -0.78, 0.0), (1.48, 0.0, 0.92))
wb.occupies((-1.48, -0.78, 0.0), (1.48, 0.0, 2.35))
wm.make()

# Swivel shop chair (1714 front is -y -> facing 180 points -y toward -x west / workbench!)
ch_s = sets.Set(p, 'bench chair', (3.88, -0.82, F), 180, 22)
_ch = ch_s.game(1714, 0, 0, 0)
ch_s.mesh.solid((-0.30, -0.30, 0.0), (0.30, 0.30, 1.05))
ch_s.mesh.make()

# ---------------------------------------------------------------------------------------------------- north-east rental counter & clerk wall
# Counter runs east-west at y = 0.76 (x = 7.05..9.65, width 2.60 m, depth 0.64 m).
# Clerk stands north of counter (y = 1.15..2.32 = 1.17 m clear). Customer faces counter from south (-y).
CTR_X, CTR_Y = 8.35, 0.76
ctr = sets.Set(p, 'rental counter', (CTR_X, CTR_Y, F), 270, 24)
ctm = ctr.mesh
# ATA flight-case styled black laminate body with brushed aluminium rails & corner trim
ctm.box((-1.30, -0.32, 0.0), (1.30, 0.30, 0.89), CASE_T, (255, 255, 255))
ctm.box((-1.32, -0.34, 0.89), (1.32, 0.32, 0.94), ALU_T, (176, 182, 190))
ctm.box((-1.31, -0.33, 0.0), (1.31, -0.31, 0.09), ALU_T, (132, 138, 146))
for ex in (-1.30, -0.44, 0.44, 1.27):
    ctm.box((ex, -0.335, 0.08), (ex + 0.03, -0.31, 0.89), ALU_T, (198, 204, 212))
# Items on top (z = 0.94): small counter mirror ball, gaffer tape rolls, clipboard ledger & our 1 dry joke card!
ctm.rod((-0.88, -0.04, 0.94), (-0.88, -0.04, 0.96), 0.055, PAINT, (38, 42, 48), sides=8)
add_sphere(ctm, (-0.88, -0.04, 1.055), 0.095, segs=10, rings=7, light=1.4)
ctm.rod((-0.44, -0.08, 0.94), (-0.44, -0.08, 0.995), 0.068, ALU_T, (186, 190, 196), sides=10)
ctm.rod((-0.44, -0.08, 0.995), (-0.44, -0.08, 1.045), 0.066, PAINT, (28, 30, 34), sides=10)
ctm.box((0.02, -0.14, 0.94), (0.28, 0.16, 0.96), PAINT, (152, 114, 72))         # clipboard
ctm.box((0.05, -0.11, 0.96), (0.25, 0.12, 0.966), PAINT, (238, 234, 222))       # rental sheet
# Dry stagehand joke card facing entering customers (-y south!)
ctm.box((-0.18, -0.28, 0.94), (0.24, -0.255, 1.15), PAINT, (42, 46, 52))
ctm.face([(-0.17, -0.285, 0.95), (0.23, -0.285, 0.95), (0.23, -0.285, 1.14), (-0.17, -0.285, 1.14)],
         (0, -1, 0), KNOT_T, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
ctm.solid((-1.32, -0.34, 0.0), (1.32, 0.32, 0.94))
ctr.occupies((-1.32, -0.34, 0.0), (1.32, 0.32, 1.25))
ctm.make()

# Industrial POS register 2422 (keys at +y -> facing 270 puts +y keys pointing north toward clerk!)
till_s = sets.Set(p, 'pos till', (CTR_X + 0.68, CTR_Y + 0.04, F + 0.94), 270, 25)
till_s.game(2422, 0, 0, 0)
# Desk telephone next to the till facing the clerk (north)
sets.telephone(p, (CTR_X - 0.12, CTR_Y + 0.08, F + 0.94), 90, colour=(48, 52, 58), seed=26)

# Rear north wall open steel shelving behind the clerk (thin back + 2 sides + 4 open shelves so goods are clearly visible!)
bshelf = sets.Set(p, 'back shelves', (CTR_X, Y1, F), 270, 27)
bsm = bshelf.mesh
bsm.box((-1.15, -0.05, 0.0), (1.15, -0.02, 1.65), PAINT, (34, 36, 42))        # thin back panel
bsm.box((-1.15, -0.38, 0.0), (-1.11, -0.02, 1.65), ALU_T, (108, 114, 122))   # left upright
bsm.box((1.11, -0.38, 0.0), (1.15, -0.02, 1.65), ALU_T, (108, 114, 122))     # right upright
for sz in (0.42, 0.84, 1.26, 1.64):
    bsm.box((-1.12, -0.39, sz - 0.025), (1.12, -0.02, sz + 0.015), ALU_T, (148, 154, 162))
# Boxed spare PAR bulbs, fog jugs & gaffer-tape sleeves sitting openly on the shelves
for i, bx in enumerate((-0.86, -0.46, -0.06, 0.34, 0.74)):
    bsm.box((bx - 0.14, -0.33, 1.275), (bx + 0.14, -0.08, 1.50), PAINT, ((166, 136, 98), (144, 118, 82))[i % 2])
for bx in (-0.74, -0.38, -0.02):
    bsm.box((bx - 0.10, -0.30, 0.855), (bx + 0.10, -0.10, 1.14), PAINT, (226, 232, 236))   # fog fluid jugs
    bsm.box((bx - 0.04, -0.24, 1.14), (bx + 0.04, -0.16, 1.19), PAINT, (44, 96, 186))      # blue jug caps
for i, col in enumerate(((28, 30, 34), (192, 196, 200), (232, 188, 46))):
    bsm.rod((0.40 + i * 0.24, -0.21, 0.855), (0.40 + i * 0.24, -0.21, 0.96), 0.078, PAINT, col, sides=6)
bsm.solid((-1.15, -0.39, 0.0), (1.15, 0.0, 1.65))
bshelf.occupies((-1.15, -0.39, 0.0), (1.15, 0.0, 1.70))
bsm.make()

# Signs on interior walls
def hang(x, y, z, facing, tex, w, h, name):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 30)
    q = [(-w / 2, -0.02, z - F - h / 2), (w / 2, -0.02, z - F - h / 2),
         (w / 2, -0.02, z - F + h / 2), (-w / 2, -0.02, z - F + h / 2)]
    s.mesh.face(q, (0, -1, 0), tex, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
    s.mesh.make()

hang(CTR_X, Y1 - 0.01, F + 2.45, 270, RATES_T, 1.76, 1.10, 'rates')
hang(X1 - 0.01, -3.72, F + 1.62, 180, HOURS_T, 0.56, 0.56, 'hours')

# ---------------------------------------------------------------------------------------------------- people (2 to 4 locals)
# Clerk stands behind the black rental counter; max 2 customers walk in from out-of-sight south behind vgsfrates11!
CLERK = (CTR_X, 1.56)
PAY = (CTR_X, -0.25)
NODES = [
    (11.35, DOOR_C),        # 1: apron just outside steel door
    (8.65, DOOR_C),         # 2: just inside doorway
    (7.65, -3.85),          # 3: entry aisle east of mirror-ball plinth
    (8.15, -1.65),          # 4: east showroom aisle
    (CTR_X, -0.25),         # 5: right in front of rental counter (pay)
    (6.10, -3.35),          # 6: south in front of mirror-ball plinth
    (4.30, -3.85),          # 7: aisle by gel cabinet
]
LINKS = '1-2,2-3,3-4,4-5,3-6,6-7'
EXITS = [(11.35, -19.20), (11.35, -21.80)]   # straight clear apron walk south of doorway, hidden behind east container wall!
SPOTS = [(5, 90), (6, 90), (7, 180), (4, 180)]

def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))

box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, GROUND), *local(X1, Y1, H + 0.25))
p.zone_numbers = 'Rotation=0.000'
p.ini = '''[Indoor.StageLightsLV]
Box=%s
Rotation=0.0000
Sky=2
Windows=0

[Shop.StageLightsLV]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,45
Clerk=29, %.2f,%.2f,%.2f, 180
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=5, 0
''' % (box, node(6.2, -2.5), *local(*CLERK, F + 1.0), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, h) for i, (n, h) in enumerate(SPOTS)))

# 1 technician inspecting the disassembled smoke machine at the workbench (+ 1 roadie checking the dimmer rack)
CROWD = [
    (50, (3.62, -1.52), 90, 'COP_AMBIENT, Copbrowse_loop'),
    (158, (5.25, -5.55), 180, 'COP_AMBIENT, Copbrowse_loop'),
]
p.ini += '\n[Crowd.StageLightsLV]\nRadius=45\nCenter=%s\n' % node(6.2, -2.5) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), heading, i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(12.2, DOOR_C, GROUND + 0.35)
p.opening((X1, OPEN_Y0, F), (OUTER_X, OPEN_Y1, OPEN_TOP), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'door inside': (8.65, DOOR_C),
    'rental counter': PAY,
    'behind counter': CLERK,
    'mirror plinth': (6.10, -3.15),
    'gel cabinet': (3.75, -4.80),
    'workbench': (3.95, -0.05),
    'cable rack': (6.90, -5.85),
    'dimmer rack': (4.90, -5.75),
    'open flight case': (3.55, -5.75),
    'north showroom': (5.80, 0.35),
}.items()}

EYES = [local(*q) for q in (
    (8.75, DOOR_C, F + 1.65),
    (7.65, -3.85, F + 1.65),
    (6.10, -3.35, F + 1.65),
    (8.15, -1.65, F + 1.65),
    (CTR_X, -0.35, F + 1.65),
    (CTR_X, 1.56, F + 1.65),
    (4.15, -4.80, F + 1.65),
    (4.15, -0.70, F + 1.65),
    (5.50, -5.60, F + 1.65),
    (6.80, -5.60, F + 1.65),
    (5.80, 0.45, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=76, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((19.5, -3.4, GROUND + 2.2), (10.0, -4.6, GROUND + 2.0), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((6.12, -2.50, 11.2), (6.12, -2.48, F), (1280, 800), 54, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((9.15, -4.95, F + 1.68), (3.80, -1.45, F + 1.35), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((8.25, 0.05, F + 1.72), (3.30, -3.90, F + 1.15), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    bench = look((4.45, -1.85, F + 1.55), (2.75, -0.60, F + 1.02), (1280, 800), 74)
    bench.save(os.path.join(folder, 'workbench.png'))
    counter_v = look((6.20, -2.40, F + 1.65), (8.45, 1.05, F + 1.10), (1280, 800), 78)
    counter_v.save(os.path.join(folder, 'counter.png'))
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
