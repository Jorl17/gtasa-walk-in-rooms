"""Cornerstone Hardware & Paint in Montgomery: the fire-scarred SE corner unit of sw_block02 / sw_block02alpha.

A 1992 small-town hardware, paint and key-cutting store fitted into the big brick corner storefront below the
smoke-blackened upper stories. Exposed warm brick perimeter walls echo the historic exterior, paired with a crisp
cream-plaster workshop partition (painted concrete block inside), embossed pressed-metal tin ceiling, warm worn
oak floorboards in the showroom and sealed concrete in the back room, wide hunter-green enamel industrial dish
lamps over the aisles and twin fluorescent tubes in the workshop, an oak checkout and key-cutting counter with an
antique brass crank register facing the double street entrance, two low double-sided hardware gondolas, a paint wall
with a colour-swatch board, and two low storefront window ledges below the sill line so nothing crosses the glass.

One quiet joke ties to the charred upstairs wall: a small display of red fire extinguishers and smoke alarms by
the corner pillar marked "20% OFF (Ask about upstairs)".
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

p = Place('BlockMontgomery', 'sw_block02alpha', (1331, 376), 101460, shared=True)

# sw_block02alpha (13009) is only the smoke-decal overlay (0 collision) glued onto sw_block02 (13008).
# Both share the exact same rotation (-24.565 deg). Use sw_block02 as the real solid building we cut and check,
# while keeping sw_block02alpha intact in p.context (it already has openings over both ground-floor windows).
ALPHA = p.building
MAIN = next(t for t in p.context if t.name == 'sw_block02')
SHIFT = MAIN.local(ALPHA.world((0, 0, 0)))  # alpha_local + SHIFT == main_local
p.building = MAIN
p.original = MAIN
p.in_game = MAIN
B = p.building


def a_to_b(q):
    """Convert a point or tuple from sw_block02alpha local coords into sw_block02 local coords."""
    arr = np.asarray(q, float)
    return arr + SHIFT


def local(*q):
    """World coordinates of a point given in sw_block02alpha local frame."""
    return ALPHA.world(q)


# Frame of sw_block02alpha (aligned with sw_block02, rotation -24.565 deg):
# Flat sidewalk around both streets at z = -4.422 (world z = 18.555).
F = -4.40                           # 2.2 cm step up from sidewalk
H = -1.52                           # 2.88 m ceiling, cleanly below 2nd-floor slab (-1.448)
CEIL_H = H - F                      # 2.88 m
X0, X1 = -7.65, 2.80                # inner west and east faces (10.45 m wide)
Y0, Y1 = -2.38, 9.25                # inner south and north faces (11.63 m deep)

# Exact painted/recessed doors & storefront windows measured from sw_block02:
# South single door (recessed behind brick reveal, steps cut flat to sidewalk):
DOOR_S_RAW = (-7.145, -6.142, -1.760)
DOOR_S_C = -6.643
DOOR_S = (DOOR_S_C - 0.445, DOOR_S_C + 0.445, F + 2.07)     # 0.89 x 2.07 clear

# East double door (recessed behind brick reveal, flat at sidewalk):
DOOR_E_RAW = (6.555, 8.871, -1.907)
DOOR_E_C = 7.713
DOOR_E = (DOOR_E_C - 0.92, DOOR_E_C + 0.92, F + 2.07)       # 1.84 x 2.07 clear for double shop_narrow

# Huge boarded-up storefront windows turned into clear real glass:
WIN_S = (-3.202, 2.128)             # 5.33 m wide on south street
WIN_E = (-1.418, 4.538)             # 5.96 m wide on east street
SILL, HEAD = -3.704, -2.138         # 0.70 m sill to 2.26 m head above floor
SOUTH_GLASS, EAST_GLASS = -2.53, 2.96

# Interior back workshop partition (NW corner: X0..-2.85, Y = 4.65..Y1):
PART_X, PART_Y = -2.85, 4.65
WORK_DOOR = (5.75, 7.15, F, F + 2.12)  # 1.40 m wide open doorway into workshop
THICK = 0.12

# ---------------------------------------------------------------------------------------------------- textures
for name, archive in (('toolwall1', 'genintintcarint3'), ('tool_store2', 'genintintcarint3')):
    p.texture(name, like=(archive, name))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='georgiab'):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 30))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.86 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


CREAM = (240, 233, 214)
INK = (34, 32, 28)
# Slightly richer colours balanced for both scene.py and in-game rendering
HUNTER = (32, 74, 54)               # matches the green awnings on sw_block02
HUNTER_DARK = (24, 56, 40)
RUST = (146, 40, 32)
GOLD = (204, 166, 78)
OAK_DARK = (98, 68, 42)
RED_ENAMEL = (168, 30, 26)
GREEN_ENAMEL = (30, 86, 56)
BLUE_ENAMEL = (38, 76, 132)
GOLD_ENAMEL = (198, 148, 32)
ORANGE_ENAMEL = (198, 82, 26)
STEEL = sets.STEEL
WOOD = sets.WOOD
DARK = sets.DARK

# Warm worn wood floor planks (game texture ah_yelplnks, laid lengthwise down the aisles)
FLOOR_T = 'ah_yelplnks'
FLOOR_COL = (212, 192, 162)
BRICK_T = 'des_brick1'
BRICK_COL = (246, 238, 224)
BLOCK_T = sets.CINDER
BLOCK_COL = (218, 224, 214)

# Warm plaster wall paint
paint = np.random.RandomState(32).normal(236, 3, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('hw_paint', Image.fromarray(np.clip(paint, 0, 255).astype(np.uint8)), plain=True)

# Honey oak plank texture (wainscoting, counters, sills)
rng = np.random.RandomState(33)
oak_arr = np.zeros((128, 128, 3), dtype=float)
oak_arr[:, :] = (162, 122, 80)
for x in range(0, 128, 16):
    oak_arr[:, x:x + 16] += rng.uniform(-9, 9)
    oak_arr[:, x:x + 1] -= 36
oak_arr += rng.normal(0, 4, (128, 128, 1))
OAK_T = p.texture('hw_oak', Image.fromarray(np.clip(oak_arr, 0, 255).astype(np.uint8)), plain=True)

# Ribbed dark rubber doormat
mat = Image.new('RGB', (64, 64), (56, 54, 50))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(32, 30, 28))
MAT_T = p.texture('hw_mat', mat, plain=True)

# Concrete workshop floor
conc = np.random.RandomState(34).normal(146, 8, (128, 128, 1)).repeat(3, 2)
CONC_T = p.texture('hw_conc', Image.fromarray(np.clip(conc, 0, 255).astype(np.uint8)), plain=True)

# Paint colour-swatch board
swatch = Image.new('RGB', (512, 256), CREAM)
dsw = ImageDraw.Draw(swatch)
dsw.rectangle((6, 6, 505, 249), outline=HUNTER, width=5)
dsw.text((256, 32), 'MONTGOMERY PAINT COLOURS', font=font(24, 'georgiab'), fill=HUNTER, anchor='mm')
palette = [
    [(238, 232, 210), (218, 200, 164), (192, 158, 114), (156, 110, 72), (108, 72, 48), (68, 48, 36)],
    [(216, 226, 212), (168, 194, 164), (112, 150, 118), (64, 112, 82), (38, 78, 58), (28, 52, 40)],
    [(218, 226, 236), (166, 188, 210), (114, 146, 180), (74, 104, 142), (48, 72, 106), (34, 48, 74)],
    [(242, 220, 196), (226, 178, 122), (206, 128, 72), (178, 78, 54), (138, 48, 42), (96, 38, 36)],
]
for r, row in enumerate(palette):
    for c, col in enumerate(row):
        x0 = 28 + c * 78
        y0 = 58 + r * 44
        dsw.rectangle((x0, y0, x0 + 68, y0 + 34), fill=col, outline=(120, 116, 108), width=1)
SWATCH_T = p.texture('hw_swatch', swatch)

# Signs
sign('hw_ext_sign', (512, 128), HUNTER, [(0.40, 'CORNERSTONE', .40, CREAM), (0.76, 'HARDWARE & PAINT', .23, GOLD)], border=GOLD, face='georgiab')
sign('hw_side_sign', (512, 128), HUNTER, [(0.36, 'WILL-CALL', .40, CREAM), (0.74, '& KEY CUTTING', .28, GOLD)], border=GOLD, face='georgiab')
sign('hw_keys', (512, 128), CREAM, [(0.5, 'KEYS CUT WHILE YOU WAIT', .42, HUNTER)], border=HUNTER, face='georgiab')
sign('hw_paint_sgn', (512, 128), HUNTER, [(0.5, 'PAINT & STAIN MIXING', .44, CREAM)], border=GOLD, face='georgiab')
sign('hw_work', (256, 64), CREAM, [(0.5, 'WORKSHOP', .50, HUNTER)], border=HUNTER, face='arialbd')
sign('hw_exting', (256, 256), CREAM, [
    (0.16, 'SPECIAL', .18, RUST),
    (0.36, 'FIRE EXTINGUISHERS', .10, INK),
    (0.51, '& SMOKE ALARMS', .10, INK),
    (0.68, '20% OFF', .20, RUST),
    (0.86, '(Ask about upstairs)', .085, HUNTER),
], border=RUST, face='arialbd')
sign('hw_hours', (256, 256), CREAM, [
    (0.18, 'OPEN', .22, HUNTER),
    (0.42, 'Mon - Sat  7 - 6', .11, INK),
    (0.58, 'Sunday  9 - 2', .11, INK),
    (0.75, 'Keys  -  Paint  -  Tools', .09, RUST),
    (0.88, 'Montgomery, SA', .085, HUNTER),
], border=HUNTER, face='arialbd')
sign('hw_tip', (256, 128), CREAM, [
    (0.32, 'We fix what your', .19, INK),
    (0.66, 'brother-in-law fixed.', .18, RUST),
], border=HUNTER, face='arialbd')

# 1992 calendar
cal = Image.new('RGB', (256, 256), (242, 238, 226))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 72), fill=HUNTER)
dc.text((128, 28), 'MONTGOMERY', font=font(22, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 54), 'SEPTEMBER 1992', font=font(16, 'arialbd'), fill=GOLD, anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 90), ch, font=font(15, 'arialbd'), fill=RUST if i == 0 else HUNTER, anchor='mm')
dc.line((10, 104, 246, 104), fill=(180, 174, 162), width=2)
day = 1
for r in range(5):
    for c in range(7):
        if r == 0 and c < 2:      # Sept 1992 started on Tuesday
            continue
        if day > 30:
            break
        x, y = 22 + c * 35, 122 + r * 24
        if day == 12:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=RUST, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=OAK_DARK, width=4)
CAL_T = p.texture('hw_cal', cal)

# ---------------------------------------------------------------------------------------------------- room shell
# All sets are built in sw_block02alpha frame, then placed via a_to_b() into sw_block02 frame.
shell = sets.Set(p, 'walls', a_to_b((0, 0, 0)), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255), along_y=False):
    uv = None
    if along_y:
        uv = [(y0 / tile_sz, x0 / tile_sz), (y0 / tile_sz, x1 / tile_sz), (y1 / tile_sz, x1 / tile_sz), (y1 / tile_sz, x0 / tile_sz)]
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, uv=uv, light=light)


def wall(axis, at, a0, a1, facing, holes=(), tex=BRICK_T, tile_sz=1.6, col=BRICK_COL):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, tex, col, tile_sz)
            z = max(z, g1)
    # Hunter-green skirting and cream cornice
    for z0, z1, trim_col, thick in ((F, F + 0.11, HUNTER_DARK, 0.02), (H - 0.08, H, (226, 220, 206), 0.025)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PAINT, trim_col)


def solid_wall(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.09 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Showroom floor (warm worn wood planks lengthwise down aisles) and workshop floor (clean concrete)
flat(X0, Y0, X1, PART_Y, F, True, FLOOR_T, 1.50, colour=FLOOR_COL, along_y=True)
flat(PART_X, PART_Y, X1, Y1, F, True, FLOOR_T, 1.50, colour=FLOOR_COL, along_y=True)
flat(X0, PART_Y, PART_X, Y1, F, True, CONC_T, 1.40)

# Doorway floor thresholds extending right to the outer brick wall lines
flat(DOOR_S_RAW[0], -2.72, DOOR_S_RAW[1], Y0, F, True, FLOOR_T, 1.50, colour=FLOOR_COL, along_y=True)
flat(X1, DOOR_E_RAW[0], 3.04, DOOR_E_RAW[1], F, True, FLOOR_T, 1.50, colour=FLOOR_COL, along_y=True)

# Solid floor slab extending slightly beneath walls so nothing slips through
m.solid((X0 - 0.15, -2.74, F - 0.14), (3.08, Y1 + 0.15, F))

south_holes = [(DOOR_S[0], DOOR_S[1], F, DOOR_S[2]), (WIN_S[0], WIN_S[1], SILL, HEAD)]
east_holes = [(DOOR_E[0], DOOR_E[1], F, DOOR_E[2]), (WIN_E[0], WIN_E[1], SILL, HEAD)]

# Outer perimeter walls: exposed warm brick in showroom, painted concrete block inside workshop
wall(1, Y0, X0, X1, 1, south_holes)
wall(0, X1, Y0, Y1, -1, east_holes)
wall(0, X0, Y0, PART_Y, 1)
wall(0, X0, PART_Y, Y1, 1, tex=BLOCK_T, tile_sz=0.8, col=BLOCK_COL)
wall(1, Y1, X0, PART_X, -1, tex=BLOCK_T, tile_sz=0.8, col=BLOCK_COL)
wall(1, Y1, PART_X, X1, -1)

solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(0, X1, Y0, Y1, 1, east_holes)
solid_wall(0, X0, Y0, Y1, -1)
solid_wall(1, Y1, X0, X1, 1)

# Workshop interior partition walls (NW corner) — double-sided with open 1.40 m doorway at east wall!
def partition_x(at_x, y0, y1, holes=()):
    wall(0, at_x, y0, y1, 1, holes, tex=PAINT, tile_sz=1.0, col=(242, 236, 222))
    wall(0, at_x - THICK, y0, y1, -1, holes, tex=BLOCK_T, tile_sz=0.8, col=BLOCK_COL)
    cuts = sorted({y0, y1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                m.solid((at_x - THICK, u0, z), (at_x, u1, g0))
            z = max(z, g1)
    # Trim edges of open doorway
    for hy0, hy1, hz0, hz1 in holes:
        m.box((at_x - THICK - 0.015, hy0 - 0.04, hz0), (at_x + 0.015, hy0, hz1), PAINT, HUNTER_DARK)
        m.box((at_x - THICK - 0.015, hy1, hz0), (at_x + 0.015, hy1 + 0.04, hz1), PAINT, HUNTER_DARK)
        m.box((at_x - THICK - 0.015, hy0 - 0.04, hz1), (at_x + 0.015, hy1 + 0.04, hz1 + 0.06), PAINT, HUNTER_DARK)


def partition_y(at_y, x0, x1):
    wall(1, at_y, x0, x1, -1, tex=PAINT, tile_sz=1.0, col=(242, 236, 222))
    wall(1, at_y + THICK, x0, x1, 1, tex=BLOCK_T, tile_sz=0.8, col=BLOCK_COL)
    m.solid((x0, at_y, F), (x1, at_y + THICK, H))


partition_x(PART_X, PART_Y, Y1, [WORK_DOOR])
partition_y(PART_Y, X0, PART_X)
# Neat corner endcap sealing the outer joint of the two partition walls
m.box((PART_X - THICK, PART_Y, F), (PART_X, PART_Y + THICK, H), PAINT, HUNTER_DARK)

m.make()

# Embossed pressed-metal tin ceiling across the whole historic corner storefront (z in sw_block02 frame!)
sets.ceiling(p, a_to_b((X0, Y0, 0)), a_to_b((X1, Y1, 0)), float(a_to_b((0, 0, H))[2]), style='tin', colour=(248, 242, 228), seed=1)

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', a_to_b((0, 0, 0)), 270, 0)
glass = sets.Set(p, 'panes', a_to_b((0, 0, 0)), 270, 0)


def build_storefront_window(axis, a0, a1, z0, z1, pane_at, inner, panes=3):
    def fbox(u0, u1, w0, w1, deep=0.04, col=HUNTER_DARK):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = pane_at - deep, pane_at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, PAINT, col)

    fbox(a0, a1, z0, z0 + 0.055)
    fbox(a0, a1, z1 - 0.055, z1)
    fbox(a0, a0 + 0.055, z0, z1)
    fbox(a1 - 0.055, a1, z0, z1)
    for k in range(1, panes):
        u = a0 + (a1 - a0) * k / panes
        fbox(u - 0.03, u + 0.03, z0, z1)

    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (-1, 0, 0) if axis == 0 else (0, 1, 0)
    glass.mesh.face(q, normal, 'a51_glass', (214, 226, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)

    # Oak interior windowsill (cleanly inside the room face, below glass head)
    low, high = [0, 0, z0 - 0.045], [0, 0, z0 + 0.005]
    s_dir = -0.06 if axis == 0 else 0.06
    low[axis], high[axis] = sorted((inner, inner + s_dir))
    low[1 - axis], high[1 - axis] = a0 - 0.04, a1 + 0.04
    frames.mesh.box(low, high, OAK_T, (218, 192, 152))


build_storefront_window(1, WIN_S[0], WIN_S[1], SILL, HEAD, SOUTH_GLASS, Y0, panes=3)
build_storefront_window(0, WIN_E[0], WIN_E[1], SILL, HEAD, EAST_GLASS, X1, panes=3)

# Hunter-green painted steel jamb panels filling exact gaps between sw_block02 raw reveals and our door openings
# South single door (raw x = -7.145..-6.142, top = -1.760)
frames.mesh.box((DOOR_S_RAW[0], -2.69, F - 0.02), (DOOR_S[0], Y0 - 0.02, DOOR_S_RAW[2] + 0.01), PAINT, HUNTER_DARK, solid=True)
frames.mesh.box((DOOR_S[1], -2.69, F - 0.02), (DOOR_S_RAW[1], Y0 - 0.02, DOOR_S_RAW[2] + 0.01), PAINT, HUNTER_DARK, solid=True)
frames.mesh.box((DOOR_S[0], -2.69, DOOR_S[2]), (DOOR_S[1], Y0 - 0.02, DOOR_S_RAW[2] + 0.01), PAINT, HUNTER_DARK, solid=True)

# East double door (raw y = 6.555..8.871, top = -1.907) with decorative cream trim panel on the header
frames.mesh.box((X1 + 0.02, DOOR_E_RAW[0], F - 0.02), (3.00, DOOR_E[0], DOOR_E_RAW[2] + 0.01), PAINT, HUNTER_DARK, solid=True)
frames.mesh.box((X1 + 0.02, DOOR_E[1], F - 0.02), (3.00, DOOR_E_RAW[1], DOOR_E_RAW[2] + 0.01), PAINT, HUNTER_DARK, solid=True)
frames.mesh.box((X1 + 0.02, DOOR_E[0], DOOR_E[2]), (3.00, DOOR_E[1], DOOR_E_RAW[2] + 0.01), PAINT, HUNTER_DARK, solid=True)
# Subtle recessed transom frame & horizontal molding bar above the double doors
frames.mesh.box((2.985, DOOR_E_RAW[0] + 0.06, DOOR_E[2] + 0.04), (3.015, DOOR_E_RAW[1] - 0.06, DOOR_E[2] + 0.08), PAINT, GOLD)
frames.mesh.box((2.99, DOOR_E[0] + 0.08, DOOR_E[2] + 0.14), (3.01, DOOR_E[1] - 0.08, DOOR_E_RAW[2] - 0.08), PAINT, (36, 76, 56))

frames.mesh.make()
glass.mesh.make(glass=True)

# Swinging clear storefront doors (both sides open ±90 deg!)
south_door = p.door('shop_narrow', a_to_b((DOOR_S_C - 0.475, -2.53, F)), 0)
east_door_s = p.door('shop_narrow', a_to_b((2.92, DOOR_E_C - 0.951, F)), 90)
east_door_n = p.door('shop_narrow', a_to_b((2.92, DOOR_E_C + 0.951, F)), 270)


# Exterior signs mounted cleanly above the east double entrance and south side door
def ext_sign(pos_a, w, h, z_bot, tex, facing_axis, facing_sign):
    d = 0.03
    if facing_axis == 0:  # east wall (+x outward)
        v = np.array([
            [0.005, -w / 2, z_bot], [0.005, w / 2, z_bot], [0.005, w / 2, z_bot + h], [0.005, -w / 2, z_bot + h],
            [-d, -w / 2, z_bot], [-d, w / 2, z_bot], [-d, w / 2, z_bot + h], [-d, -w / 2, z_bot + h],
        ], float)
        n = np.array([[1, 0, 0]] * 4 + [[-1, 0, 0]] * 4, float)
    else:  # south wall (-y outward)
        v = np.array([
            [-w / 2, -0.005, z_bot], [w / 2, -0.005, z_bot], [w / 2, -0.005, z_bot + h], [-w / 2, -0.005, z_bot + h],
            [-w / 2, d, z_bot], [w / 2, d, z_bot], [w / 2, d, z_bot + h], [-w / 2, d, z_bot + h],
        ], float)
        n = np.array([[0, -1, 0]] * 4 + [[0, 1, 0]] * 4, float)
    t = np.array([[0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
    mat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
    uv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
    day = np.full((8, 4), 255, np.uint8)
    mats = [dff.material(tex, (255, 255, 255, 255), (1.0, 0.0, 1.0)), dff.material(PAINT, (*HUNTER_DARK, 255), (1.0, 0.0, 1.0))]
    p.wall_sign([dff.Part(v, t, mat, mats, uv, n, day, day)], a_to_b(pos_a))


ext_sign((3.04, DOOR_E_C, F), 2.38, 0.56, 2.55, 'hw_ext_sign', 0, 1)
ext_sign((DOOR_S_C, -2.72, F), 1.48, 0.36, 2.70, 'hw_side_sign', 1, -1)

# ---------------------------------------------------------------------------------------------------- cut sw_block02
# Visual & collision cuts keep every other unit of sw_block02 completely untouched.
vis_holes = [
    ((DOOR_S_RAW[0], -2.80, -4.43), (DOOR_S_RAW[1], Y0 + 0.01, DOOR_S_RAW[2] + 0.005)),
    ((X1 - 0.01, DOOR_E_RAW[0], -4.43), (3.15, DOOR_E_RAW[1], DOOR_E_RAW[2] + 0.005)),
    ((WIN_S[0], -2.80, SILL), (WIN_S[1], Y0 + 0.01, HEAD)),
    ((X1 - 0.01, WIN_E[0], SILL), (3.15, WIN_E[1], HEAD)),
]
col_holes = [
    ((DOOR_S_RAW[0], -2.92, -4.46), (DOOR_S_RAW[1], Y0 + 0.02, DOOR_S_RAW[2] + 0.02)),
    ((X1 - 0.02, DOOR_E_RAW[0], -4.46), (3.25, DOOR_E_RAW[1], DOOR_E_RAW[2] + 0.02)),
    ((WIN_S[0], -2.92, SILL), (WIN_S[1], Y0 + 0.02, HEAD)),
    ((X1 - 0.02, WIN_E[0], SILL), (3.25, WIN_E[1], HEAD)),
]

ROOM_A = ((X0 - 0.02, Y0 - 0.02, -4.43), (X1 + 0.02, Y1 + 0.02, -1.46))
ROOM_B = (a_to_b(ROOM_A[0]), a_to_b(ROOM_A[1]))

parts = []
for q in B.parts:
    q = cut.part(q, *ROOM_B)
    for lo, hi in vis_holes:
        q = cut.part(q, a_to_b(lo), a_to_b(hi))
    parts.append(q)

# Brick reveals matching sw_block02's own texture (never our own archive on the building!)
BRICK_UV = 0.25
parts.append(cut.frame(a_to_b((DOOR_S_RAW[0], -2.72, -4.43)), a_to_b((DOOR_S_RAW[1], Y0, DOOR_S_RAW[2])), 1, 'sw_brewbrick01', uv=BRICK_UV))
parts.append(cut.frame(a_to_b((X1, DOOR_E_RAW[0], -4.43)), a_to_b((3.04, DOOR_E_RAW[1], DOOR_E_RAW[2])), 0, 'sw_brewbrick01', uv=BRICK_UV))
parts.append(cut.frame(a_to_b((WIN_S[0], -2.69, SILL)), a_to_b((WIN_S[1], Y0, HEAD)), 1, 'sw_brewbrick01', uv=BRICK_UV))
parts.append(cut.frame(a_to_b((X1, WIN_E[0], SILL)), a_to_b((3.12, WIN_E[1], HEAD)), 0, 'sw_brewbrick01', uv=BRICK_UV))

solid = cut.collision(B.collision, *ROOM_B)
for lo, hi in col_holes:
    solid = cut.collision(solid, a_to_b(lo), a_to_b(hi))
p.change_building(parts, solid)
B = p.building

# Occluders in occluLA.ipl that overlap our corner room and would hide it in game.
p.map_lines.append('NoOccluder=1322.24, 383.878, 18.4046')
p.map_lines.append('NoOccluder=1336.27, 389.523, 18.4046')

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), a_to_b((x, y, z)), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def paint_can(mesh, cx, cy, z, r=0.085, h=0.19, label_col=RED_ENAMEL):
    """A 1-gallon metal paint can with rim and wire bail ear dots."""
    mesh.rod((cx, cy, z), (cx, cy, z + h), r, STEEL, (164, 168, 174), sides=10)
    mesh.rod((cx, cy, z + 0.025), (cx, cy, z + h - 0.03), r + 0.002, PAINT, label_col, sides=10)
    mesh.rod((cx, cy, z + h), (cx, cy, z + h + 0.012), r + 0.004, STEEL, (140, 144, 150), sides=10)


def toolbox(mesh, cx, cy, z, length=0.44, width=0.20, height=0.18, colour=RED_ENAMEL):
    """A classic red steel hip-roof toolbox with chrome handle."""
    mesh.box((cx - length / 2, cy - width / 2, z), (cx + length / 2, cy + width / 2, z + height * 0.68), PAINT, colour)
    mesh.box((cx - length / 2, cy - width * 0.42, z + height * 0.68), (cx + length / 2, cy + width * 0.42, z + height), PAINT,
             tuple(min(255, c + 12) for c in colour))
    mesh.rod((cx - 0.08, cy, z + height + 0.03), (cx + 0.08, cy, z + height + 0.03), 0.01, STEEL, (200, 204, 210), sides=6)
    mesh.box((cx - 0.09, cy - 0.01, z + height), (cx - 0.07, cy + 0.01, z + height + 0.035), STEEL, (200, 204, 210))
    mesh.box((cx + 0.07, cy - 0.01, z + height), (cx + 0.09, cy + 0.01, z + height + 0.035), STEEL, (200, 204, 210))


def extinguisher(mesh, cx, cy, z, r=0.078, h=0.48):
    """A bright red commercial fire extinguisher with black hose & brass valve."""
    mesh.rod((cx, cy, z), (cx, cy, z + h), r, PAINT, RED_ENAMEL, sides=10)
    mesh.rod((cx, cy, z + h), (cx, cy, z + h + 0.05), r * 0.65, PAINT, RED_ENAMEL, sides=10)
    mesh.rod((cx, cy, z + h + 0.05), (cx, cy, z + h + 0.09), 0.024, STEEL, (186, 152, 62), sides=8)
    mesh.box((cx - 0.015, cy - 0.01, z + h + 0.08), (cx + 0.06, cy + 0.01, z + h + 0.115), STEEL, (32, 34, 38))
    mesh.rod((cx - 0.06, cy, z + h + 0.06), (cx - r - 0.015, cy, z + 0.18), 0.012, STEEL, (28, 30, 34), sides=6)


def hang(x, y, z, facing, texture, width, height, name):
    s = sets.Set(p, 'sign ' + name, a_to_b((x, y, F)), facing, 19)
    q = [(u, -0.02, z - F + w) for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# ---------------------------------------------------------------------------------------------------- checkout & key counter
# Counter runs N-S at X = -0.35, Y = 5.05..8.05 (3.0 m long), customer front EAST (+x) facing double door!
# Leaves 1.20 m clerk walkway at the north end (Y = 8.05..9.25) and wide 2.78 m entrance lobby east!
CTR_X, CTR_Y = -0.35, 6.55
ctr = sets.Set(p, 'checkout counter', a_to_b((CTR_X, CTR_Y, F)), 0, 10)  # local -y faces +x (east, customer)
cm = ctr.mesh
cm.box((-1.50, -0.36, 0.0), (1.50, 0.34, 0.88), OAK_T, (214, 184, 142))
cm.box((-1.50, -0.37, 0.0), (1.50, -0.35, 0.11), PAINT, HUNTER_DARK)
for u in (-1.02, -0.34, 0.34, 1.02):
    cm.box((u - 0.28, -0.375, 0.16), (u + 0.28, -0.355, 0.78), OAK_T, (180, 140, 96))
cm.box((-1.54, -0.40, 0.88), (1.54, 0.38, 0.93), OAK_T, (232, 208, 170))
# Key-duplicating machine on north half of counter (local x = -1.15..-0.75)
cm.box((-1.26, -0.22, 0.93), (-0.82, 0.16, 0.99), STEEL, (82, 92, 96))
cm.box((-1.22, -0.10, 0.99), (-0.86, 0.12, 1.13), STEEL, (124, 134, 138))
cm.rod((-1.16, -0.16, 1.04), (-1.16, -0.16, 1.10), 0.035, STEEL, (198, 202, 206), sides=8)
# Brass service bell + stack of hardware kraft bags + joke tip sign
cm.rod((0.30, -0.20, 0.93), (0.30, -0.20, 0.985), 0.048, STEEL, (216, 178, 86), sides=10)
for i in range(3):
    cm.box((0.92 + i * 0.02, -0.24, 0.93 + i * 0.022), (1.18 + i * 0.02, 0.04, 0.95 + i * 0.022), PAINT, (214, 190, 146))
cm.box((0.40, -0.30, 0.93), (0.74, -0.275, 1.10), PAINT, HUNTER_DARK,
       faces={'y': dict(texture='hw_tip', colour=(255, 255, 255), fit=True)})
cm.solid((-1.52, -0.38, 0), (1.52, 0.36, 0.93))
ctr.occupies((-1.52, -0.38, 0), (1.52, 0.36, 1.15))
cm.make()

# Antique brass crank register (keys face -x west toward the clerk!)
sets.till(p, a_to_b((CTR_X - 0.06, CTR_Y - 0.12, F + 0.93)), 180, kind='brass', seed=11)
sets.telephone(p, a_to_b((CTR_X + 0.02, CTR_Y - 0.65, F + 0.93)), 180, (46, 52, 50))
sets.cup(p, a_to_b((CTR_X - 0.20, CTR_Y - 0.96, F + 0.93)), 180, (240, 234, 218), mug=True, seed=12)

# Pegboard key wall behind checkout counter (on east face of workshop partition, X = PART_X)
hang(PART_X + 0.015, 8.20, F + 1.65, 0, 'toolwall1', 1.45, 0.85, 'key_peg1')
hang(PART_X + 0.015, 8.20, F + 2.38, 0, 'hw_keys', 1.56, 0.36, 'keys_sign')
# Small back counter shelf for boxed locks & fasteners behind clerk (Y = 7.40..9.05)
sets.shelves(p, a_to_b((PART_X, 8.20, F)), 0, units=1, levels=2, height=0.88, goods=('tools', 'cleaning'),
             frame=STEEL, colour=(88, 102, 96), seed=15)

# ---------------------------------------------------------------------------------------------------- showroom gondolas (low!)
# Two low double-sided hardware aisles (height = 1.42 m so sunlight from both huge windows sweeps the room!)
sets.shelves(p, a_to_b((-3.30, 1.05, F)), 0, units=2, levels=3, height=1.42, double=True,
             goods=('tools', 'cleaning'), frame=STEEL, colour=(110, 126, 118), seed=21)
sets.shelves(p, a_to_b((-0.45, 1.05, F)), 0, units=2, levels=3, height=1.42, double=True,
             goods=('cleaning', 'tools'), frame=STEEL, colour=(110, 126, 118), seed=22)

# ---------------------------------------------------------------------------------------------------- paint & colour wall (west wall)
sets.shelves(p, a_to_b((X0, 1.45, F)), 0, units=4, levels=4, height=1.96, goods=('paint', 'cleaning', 'tools'),
             frame=OAK_T, colour=(188, 152, 108), seed=25)
hang(X0 + 0.015, 1.45, F + 2.38, 0, 'hw_paint_sgn', 1.85, 0.42, 'paint_sign')

# Paint mixing & swatch table standing before the paint wall (clear aisle > 1.2 m all around!)
pmix = sets.Set(p, 'paint table', a_to_b((-5.55, 1.45, F)), 0, 26)
pmm = pmix.mesh
pmm.box((-0.90, -0.40, 0.78), (0.90, 0.40, 0.84), OAK_T, (222, 194, 154))
for lx in (-0.82, 0.76):
    for ly in (-0.34, 0.28):
        pmm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.78), STEEL, (68, 76, 74))
pmm.box((-0.78, -0.30, 0.20), (0.78, 0.30, 0.23), STEEL, (96, 104, 100))
# Row of vivid paint cans on the tabletop
for cx, cy, col in (
    (-0.62, -0.14, RED_ENAMEL), (-0.42, -0.14, GREEN_ENAMEL), (-0.22, -0.14, BLUE_ENAMEL),
    (-0.02, -0.14, GOLD_ENAMEL), (0.20, -0.14, (226, 218, 198)),
    (-0.52, 0.14, (132, 72, 36)), (-0.32, 0.14, (72, 110, 92)),
):
    paint_can(pmm, cx, cy, 0.84, r=0.075, h=0.18, label_col=col)
# Paint shaker / tinting dispenser box
pmm.box((0.46, -0.22, 0.84), (0.82, 0.22, 1.24), STEEL, (158, 164, 168))
pmm.box((0.48, -0.23, 0.90), (0.80, -0.21, 1.18), PAINT, HUNTER)
# Extra 5-gallon buckets underneath
for bx, col in ((-0.54, (214, 210, 200)), (-0.18, (214, 210, 200)), (0.18, ORANGE_ENAMEL)):
    paint_can(pmm, bx, 0.0, 0.23, r=0.125, h=0.30, label_col=col)
pmm.solid((-0.90, -0.40, 0), (0.90, 0.40, 1.04))
pmm.solid((0.46, -0.22, 1.04), (0.82, 0.22, 1.24))
pmix.occupies((-0.90, -0.40, 0), (0.90, 0.40, 1.26))
pmm.make()

# Colour swatch board mounted flat on the south face of the workshop partition wall (facing south into showroom)
hang(-5.25, PART_Y - 0.015, F + 1.62, 270, SWATCH_T, 1.72, 0.86, 'swatch_board')
# Low crate stack next to the south door (well outside door swing!)
prop(1355, X0 + 0.42, 3.85, 0)
prop(1355, X0 + 0.42, 3.85, 0, z=F + 0.40)

# ---------------------------------------------------------------------------------------------------- low storefront window ledges
# South window display ledge (top = F + 0.67 = -3.73, BELOW sill -3.704 -> zero crossing glass!)
sl = sets.Set(p, 'south ledge', a_to_b((-0.54, Y0 + 0.28, F)), 90, 30)
slm = sl.mesh
slm.box((-2.50, -0.26, 0.0), (2.50, 0.26, 0.63), OAK_T, (206, 174, 130))
slm.box((-2.54, -0.28, 0.63), (2.54, 0.28, 0.67), OAK_T, (228, 204, 166))
toolbox(slm, -1.75, 0.0, 0.67)
toolbox(slm, -1.10, 0.02, 0.67, colour=GREEN_ENAMEL)
for i, col in enumerate((RED_ENAMEL, GOLD_ENAMEL, BLUE_ENAMEL, GREEN_ENAMEL)):
    paint_can(slm, -0.25 + i * 0.24, 0.0, 0.67, r=0.08, h=0.19, label_col=col)
slm.rod((1.15, 0.0, 0.67), (1.15, 0.0, 0.96), 0.14, PAINT, ORANGE_ENAMEL, sides=10)
slm.rod((1.55, 0.0, 0.67), (1.55, 0.0, 0.96), 0.14, PAINT, ORANGE_ENAMEL, sides=10)
slm.box((1.88, -0.14, 0.67), (2.28, 0.14, 0.90), STEEL, (148, 156, 158))
slm.solid((-2.54, -0.28, 0), (2.54, 0.28, 0.67))
sl.occupies((-2.54, -0.28, 0), (2.54, 0.28, 0.98))
slm.make()

# East window display ledge (top = F + 0.67 = -3.73, BELOW sill -3.704!)
el = sets.Set(p, 'east ledge', a_to_b((X1 - 0.28, 1.56, F)), 180, 31)
elm = el.mesh
elm.box((-2.85, -0.26, 0.0), (2.85, 0.26, 0.63), OAK_T, (206, 174, 130))
elm.box((-2.89, -0.28, 0.63), (2.89, 0.28, 0.67), OAK_T, (228, 204, 166))
toolbox(elm, -2.05, 0.0, 0.67)
for i, col in enumerate((RED_ENAMEL, GOLD_ENAMEL, BLUE_ENAMEL)):
    paint_can(elm, -1.25 + i * 0.24, 0.0, 0.67, r=0.08, h=0.19, label_col=col)
# Galvanized watering cans / metal pails + boxed hardware
elm.rod((0.15, 0.0, 0.67), (0.15, 0.0, 0.95), 0.13, STEEL, (164, 168, 174), sides=10)
elm.rod((0.55, 0.0, 0.67), (0.55, 0.0, 0.95), 0.13, STEEL, (164, 168, 174), sides=10)
toolbox(elm, 1.35, 0.0, 0.67, colour=GOLD_ENAMEL)
extinguisher(elm, 2.25, 0.0, 0.67)
elm.solid((-2.89, -0.28, 0), (2.89, 0.28, 0.67))
el.occupies((-2.89, -0.28, 0), (2.89, 0.28, 1.24))
elm.make()

# SE corner fire-extinguisher display (THE ONE subtle joke referencing the burnt corner above!)
fx = sets.Set(p, 'fire corner', a_to_b((X1 - 0.36, Y0 + 0.36, F)), 180, 32)
fxm = fx.mesh
fxm.box((-0.34, -0.34, 0.0), (0.34, 0.34, 0.08), STEEL, (64, 68, 72))
extinguisher(fxm, -0.14, 0.0, 0.08)
extinguisher(fxm, 0.14, 0.0, 0.08)
fxm.solid((-0.34, -0.34, 0), (0.34, 0.34, 0.65))
fx.occupies((-0.34, -0.34, 0), (0.34, 0.34, 0.65))
fxm.make()
hang(X1 - 0.015, Y0 + 0.42, F + 1.56, 180, 'hw_exting', 0.52, 0.52, 'exting_sign')

# ---------------------------------------------------------------------------------------------------- back workshop room
# Heavy timber workbench along the north wall (X = -7.35..-4.75, Y = 8.45..9.23)
wb = sets.Set(p, 'workbench', a_to_b((-5.95, Y1, F)), 270, 40)
wbm = wb.mesh
wbm.box((-1.30, -0.76, 0.84), (1.30, -0.02, 0.90), OAK_T, (212, 178, 134))
for lx in (-1.22, -0.04, 1.14):
    for ly in (-0.70, -0.10):
        wbm.box((lx, ly, 0.0), (lx + 0.08, ly + 0.08, 0.84), OAK_T, (132, 98, 66))
wbm.box((-1.20, -0.66, 0.22), (1.20, -0.08, 0.25), OAK_T, (186, 152, 110))
# Cast-iron bench vise + toolbox + drill case
wbm.box((0.72, -0.72, 0.90), (0.98, -0.44, 1.04), STEEL, (62, 74, 88))
wbm.box((0.70, -0.78, 0.96), (1.00, -0.72, 1.06), STEEL, (82, 94, 108))
toolbox(wbm, -0.75, -0.40, 0.90)
paint_can(wbm, -0.15, -0.35, 0.90, r=0.065, h=0.14, label_col=(182, 58, 48))
paint_can(wbm, 0.08, -0.38, 0.90, r=0.065, h=0.14, label_col=(58, 118, 86))
wbm.solid((-1.30, -0.76, 0), (1.30, 0, 0.90))
wb.occupies((-1.30, -0.76, 0), (1.30, 0, 1.10))
wbm.make()

# Pegboard above workbench (flat on north wall Y1, facing south = 270)
hang(-5.95, Y1 - 0.015, F + 1.56, 270, 'toolwall1', 2.15, 0.92, 'wb_peg')
hang(-5.95, Y1 - 0.015, F + 2.38, 270, 'hw_work', 1.10, 0.28, 'wb_sign')

# Workshop steel shelving on west wall (X0, Y = 5.45..8.45)
sets.shelves(p, a_to_b((X0, 6.85, F)), 0, units=3, levels=4, height=1.96, goods=('tools', 'paint', 'cleaning'),
             frame=STEEL, colour=(104, 112, 108), seed=41)

# Utility sink with chrome tap on north-east wall of workshop
sink = sets.Set(p, 'utility sink', a_to_b((-3.75, Y1, F)), 270, 42)
skm = sink.mesh
skm.box((-0.44, -0.60, 0.0), (0.44, -0.02, 0.84), STEEL, (148, 154, 158))
skm.box((-0.46, -0.62, 0.84), (0.46, -0.02, 0.88), STEEL, (192, 196, 200))
skm.box((-0.34, -0.50, 0.88), (0.34, -0.14, 0.892), STEEL, (98, 104, 110))
skm.rod((0.0, -0.32, 0.892), (0.0, -0.32, 0.898), 0.036, STEEL, (42, 44, 48), sides=8)
skm.box((-0.46, -0.06, 0.88), (0.46, -0.02, 1.04), STEEL, (192, 196, 200))
skm.solid((-0.46, -0.62, 0), (0.46, 0, 0.88))
sink.occupies((-0.46, -0.62, 0), (0.46, 0, 1.10))
skm.make()
sets.tap(p, a_to_b((-3.75, Y1 - 0.14, F + 0.88)), 270, seed=43)

# Lumber & pipe rack along south wall of workshop (inside, Y = PART_Y + THICK)
lumb = sets.Set(p, 'lumber rack', a_to_b((-5.20, PART_Y + THICK, F)), 90, 44)
lbm = lumb.mesh
lbm.box((-1.26, -0.04, 0.0), (1.26, 0.0, 1.80), STEEL, (52, 60, 58))
for rx in (-1.15, 0.0, 1.15):
    lbm.box((rx - 0.045, -0.02, 0.0), (rx + 0.045, -0.10, 1.80), STEEL, (46, 52, 50))
    for rz in (0.42, 0.92, 1.42):
        lbm.box((rx - 0.04, -0.44, rz), (rx + 0.04, -0.02, rz + 0.045), STEEL, (46, 52, 50))
# Stacked pine boards & grey PVC pipes
for row, rz in enumerate((0.46, 0.96)):
    for k in range(3):
        lbm.box((-1.28, -0.40 + k * 0.12, rz), (1.28, -0.30 + k * 0.12, rz + 0.055), OAK_T, (224 - k * 10, 188 - k * 8, 136 - k * 6))
for k in range(3):
    lbm.rod((-1.25, -0.14 - k * 0.10, 1.49), (1.25, -0.14 - k * 0.10, 1.49), 0.034, PAINT, (186, 190, 196), sides=8)
lbm.solid((-1.28, -0.46, 0), (1.28, 0, 1.60))
lumb.occupies((-1.28, -0.46, 0), (1.28, 0, 1.82))
lbm.make()

# Real-size 1.80 m wooden A-frame stepladder in workshop SE corner (clear of west shelves and east doorway)
lad = sets.Set(p, 'stepladder', a_to_b((-3.45, PART_Y + THICK + 0.44, F)), 90, 45)
ldm = lad.mesh
for sx in (-0.22, 0.22):
    ldm.rod((sx, -0.36, 0.0), (sx, -0.04, 1.76), 0.026, OAK_T, (206, 168, 118), sides=6)
    ldm.rod((sx, 0.36, 0.0), (sx, 0.04, 1.76), 0.024, OAK_T, (192, 156, 108), sides=6)
for i, z in enumerate((0.30, 0.60, 0.90, 1.20, 1.50)):
    y_f = -0.36 + (z / 1.76) * 0.32
    ldm.box((-0.23, y_f - 0.05, z), (0.23, y_f + 0.05, z + 0.028), OAK_T, (216, 182, 134))
ldm.box((-0.25, -0.09, 1.76), (0.25, 0.09, 1.79), OAK_T, (198, 162, 112))
ldm.solid((-0.25, -0.38, 0), (0.25, 0.38, 1.79))
lad.occupies((-0.25, -0.38, 0), (0.25, 0.38, 1.80))
ldm.make()

# Mop & pail beside utility sink (clear of east partition wall)
prop(1778, -3.42, 8.32, 270)

# ---------------------------------------------------------------------------------------------------- signs, calendar, mats, lamps
hang(X0 + 0.015, -1.65, F + 1.66, 0, 'hw_hours', 0.44, 0.44, 'hours')
hang(PART_X + 0.015, 5.05, F + 1.66, 0, CAL_T, 0.50, 0.50, 'calendar')
sets.picture(p, a_to_b((X1, 5.55, F)), 180, image=pictures.state_map((-200, -1200), (1600, 0), (512, 384)),
             width=0.96, height=0.72, z=1.68, mount=0.03, frame=OAK_DARK)

# Ribbed rubber doormats inside BOTH street doors
mats = sets.Set(p, 'doormats', a_to_b((0, 0, 0)), 270, 50)
mats.mesh.face([(DOOR_S_C - 0.52, Y0 + 0.04, F + 0.005), (DOOR_S_C + 0.52, Y0 + 0.04, F + 0.005),
                (DOOR_S_C + 0.52, Y0 + 0.80, F + 0.005), (DOOR_S_C - 0.52, Y0 + 0.80, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(X1 - 0.84, DOOR_E_C - 0.90, F + 0.005), (X1 - 0.04, DOOR_E_C - 0.90, F + 0.005),
                (X1 - 0.04, DOOR_E_C + 0.90, F + 0.005), (X1 - 0.84, DOOR_E_C + 0.90, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# Hunter-green enamel industrial dish lamps in showroom, bare twin fluorescent tubes in workshop
sets.ceiling_lamps(p, a_to_b((-2.50, 1.30, F)), 270, CEIL_H, rows=2, columns=3, spacing=(3.0, 2.8), style='dish', colour=(255, 240, 200))
sets.ceiling_lamps(p, a_to_b((1.10, 6.90, F)), 270, CEIL_H, rows=1, columns=1, spacing=(2.0, 2.0), style='dish', colour=(255, 240, 200))
sets.ceiling_lamps(p, a_to_b((-5.25, 7.05, F)), 270, CEIL_H, rows=1, columns=2, spacing=(2.2, 2.0), style='tube', colour=(255, 240, 200))

# ---------------------------------------------------------------------------------------------------- people (3 locals)
CLERK = (-1.45, 6.55)
PAY = (0.75, 6.55)
NODES = [
    (4.60, DOOR_E_C), (1.35, DOOR_E_C), (1.05, 6.55), (1.05, 3.60),
    (-1.85, 3.55), (-4.55, 3.55), (-4.55, -1.05), (-6.64, -1.35),
    (-6.64, -4.15), (-1.85, 1.05), (0.95, 1.05), (-4.55, 1.45),
]
LINKS = '1-2,2-3,3-4,4-5,5-6,6-12,12-7,7-8,8-9,4-11,5-10'
EXITS = [(4.60, 19.50), (4.60, 21.50)]
SPOTS = [(3, 90), (10, 270), (11, 90), (12, 90)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.BlockMontgomery]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.BlockMontgomery]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,45
Clerk=161, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=3, %.0f
''' % (box, ANGLE % 360, node(-1.6, 3.0), *local(*CLERK, F + 1.0), turn(270), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(90))

CROWD = [
    (133, (-6.72, 2.75), 90, 'COP_AMBIENT, Coplook_think'),
    (198, (-1.10, -1.32), 180, 'COP_AMBIENT, Copbrowse_loop'),
]
p.ini += '\n[Crowd.BlockMontgomery]\nRadius=45\nCenter=%s\n' % node(-1.6, 3.0) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(4.80, DOOR_E_C, F + 0.4)
# Both street windows of sw_block02 sit on a right angle turned +0.565 deg from sw_block02alpha.
# Using degrees=0.565 puts the outer edge of each window opening dead flush with the real brick wall.
p.opening(a_to_b((DOOR_S[0], -2.72, F)), a_to_b((DOOR_S[1], Y0, DOOR_S[2])), axis=1)
p.opening(a_to_b((X1, DOOR_E[0], F)), a_to_b((3.04, DOOR_E[1], DOOR_E[2])), axis=0)
p.opening((-2.665, -0.115, SILL), (2.665, 0.19, HEAD), axis=1, degrees=0.565, around=a_to_b((-0.537, -2.539, 0)))
p.opening((-0.19, -2.978, SILL), (0.115, 2.978, HEAD), axis=0, degrees=0.565, around=a_to_b((2.972, 1.560, 0)))

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'east door inside': (1.45, DOOR_E_C),
    'south door inside': (DOOR_S_C, -1.25),
    'south street outside': (DOOR_S_C, -4.15),
    'checkout counter': PAY,
    'behind counter': CLERK,
    'paint wall': (-4.55, 1.45),
    'paint table': (-4.55, 0.40),
    'tool aisle': (-1.85, 1.05),
    'east window': (1.35, 1.55),
    'south window': (-0.60, -1.10),
    'fire corner': (1.55, -1.55),
    'workshop door': (-2.15, 6.45),
    'workbench': (-5.95, 7.65),
    'utility sink': (-3.75, 7.75),
    'lumber rack': (-5.20, 5.95),
}.items()}

EYES = [local(*q) for q in (
    (1.45, DOOR_E_C, F + 1.65), (DOOR_S_C, -1.25, F + 1.65), (0.85, 5.55, F + 1.65),
    (-1.45, 6.55, F + 1.65), (-1.85, 1.05, F + 1.65), (-4.55, 1.45, F + 1.65),
    (1.15, 1.55, F + 1.65), (-0.60, -1.10, F + 1.65), (1.35, -1.25, F + 1.65),
    (-5.25, 7.25, F + 1.65), (-3.75, 7.55, F + 1.65), (-5.20, 5.95, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((15.5, 4.0, F + 2.4), (3.0, 4.0, F + 1.8), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-2.40, 3.45, F + 22.0), (-2.40, 3.48, F), (1280, 800), 50, cut=ALPHA.position[2] - 1.65)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((1.95, 7.65, F + 1.68), (-3.80, 1.80, F + 1.15), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-6.55, -1.45, F + 1.68), (0.85, 3.80, F + 1.15), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    corner = look((12.0, -12.0, F + 2.6), (0.5, 0.5, F + 1.8), (1280, 800), 60)
    corner.save(os.path.join(folder, 'corner.png'))
    workshop = look((-3.30, 5.85, F + 1.68), (-6.35, 8.65, F + 1.15), (1280, 800), 80)
    workshop.save(os.path.join(folder, 'workshop.png'))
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
