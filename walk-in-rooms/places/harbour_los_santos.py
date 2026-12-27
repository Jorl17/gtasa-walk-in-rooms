"""The watch office of Ocean Docks: the end of one cargo shed on the quay, with the two painted doors and the six painted windows
made real. The left door leads into the watch office (counter, keys, shift list, chart, radio desk, a desk that looks over the
water), the right door into the crew room (lockers, a table, coffee). The rest of the shed stays closed behind a wall.

The shed is on the map 13 times. Only this one changes (`Swap`).

All positions are in the frame of the building: the street with the two doors is at -x, and someone who looks at the doors from
outside has +y on the left."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import col
import cut
import dff
import flat
import life
import pictures
import scene
import sets
from place import Place

p = Place('HarbourLS', 'rdwarhus', (2475, -2395), 19180)
building = p.building

F = -2.86                       # our floor, 0.57 m over the quay: the painted windows then have a sill of 1.03 m
G = -3.43                       # the quay
H = F + 2.90                    # ceiling
X0, X1 = -11.29, -6.90          # inner faces of the front wall and of the wall to the cargo store
Y0, Y1 = -7.30, 7.33            # inner faces of the side walls
OUT, OUT_LEFT, OUT_RIGHT = -11.41, 7.52, -7.49  # outer faces of the shed
SEEN_LEFT, SEEN_RIGHT = 7.52, -7.475  # the side walls run 1 cm out of line: where their faces are at the windows
CREW = -3.45                    # the wall between crew room (below) and office, 10 cm thick
SILL, HEAD = F + 1.03, F + 1.78
DOORS_Y = ((-1.755, -0.865), (-5.515, -4.625))                       # openings, 0.89 m, inside the painted doors
FRONT = ((5.73, 6.50), (4.71, 5.49), (1.98, 2.75), (0.97, 1.74), (-2.79, -2.02), (-6.54, -5.77))  # y of the painted panes
LEFT_W = ((-10.46, -9.67), (-9.43, -8.65))                            # x of the panes in the side walls
RIGHT_W = ((-10.38, -9.60), (-9.36, -8.57))
INNER = (-8.22, -7.33)          # x of the door between the two rooms


# ---------------------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def worn(image, seed, amount=7, stains=0):
    rng = np.random.default_rng(seed)
    w, h = image.size
    a = np.asarray(image.convert('RGB'), float) + rng.normal(0, amount, (h, w, 1))
    for _ in range(stains):
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(w / 30, w / 8)
        yy, xx = np.mgrid[0:h, 0:w]
        d = np.hypot(xx - x, yy - y) / r
        a *= 1 - 0.09 * np.clip(1 - d, 0, 1)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def plain(name, colour, ribs=0, boards=0, seed=1, stains=3):
    """Paint: on ribbed sheet metal, on boards, or flat."""
    x = np.tile(np.arange(128), (128, 1))
    shade = np.ones((128, 128))
    if ribs:
        shade *= 1 + 0.09 * np.sin(x / 128 * ribs * 2 * math.pi)
    if boards:
        step = 128 // boards
        shade[x % step < 2] *= .62
        shade[x % step == 2] *= 1.12
    a = np.clip(np.array(colour, float) * shade[..., None], 0, 255)
    p.texture(name, worn(Image.fromarray(a.astype(np.uint8)), seed, 5, stains), plain=True)


plain('hl_tin', (206, 200, 178), ribs=8, stains=0)                # the shed inside: ribbed sheet, painted cream long ago
plain('hl_green', (78, 104, 92), boards=4, seed=2)      # boards up to the hips, dark green
plain('hl_paint', (228, 226, 216), seed=3)              # anything painted, tinted on each face
plain('hl_wood', (146, 108, 74), boards=3, seed=4)
plain('hl_steel', (140, 146, 150), seed=5)
for name, archive in (('ws_stationfloor', 'dr_gsnew'), ('concpanel_la', 'dr_gsnew'), ('concretenewb256', 'dr_gsnew'),
                      ('mp_motel_carpet1', 'dr_gsnew')):
    p.texture(name, like=(archive, name))
sets.glass(p)  # clear glass, not the wavy one of the game


def paper(name, size, ground, lines, border=None, seed=None):
    """A sign or a paper. lines: (text, y as a share of the height, letter size, colour, font[, x share])."""
    w, h = size
    image = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(image)
    if border:
        d.rectangle((4, 4, w - 5, h - 5), outline=border, width=max(2, w // 90))
    for text, y, letters, colour, face, *left in lines:
        f = font(letters, face)
        anchor, x = ('lm', left[0] * w) if left else ('mm', w / 2)
        while (x + d.textlength(text, font=f) if left else d.textlength(text, font=f) + .1 * w) > .93 * w and f.size > 6:
            f = font(f.size - 1, face)
        box = d.textbbox((x, y * h), text, font=f, anchor=anchor)
        assert .04 * w <= box[0] and box[2] <= .96 * w and .02 * h <= box[1] and box[3] <= .98 * h, (name, text, 'leaves its sign')
        d.text((x, y * h), text, font=f, fill=colour, anchor=anchor)
    p.texture(name, worn(image, len(name) if seed is None else seed, 6, 2))


INK, RED, BLUE, CREAM, WHITEP = (34, 32, 34), (150, 34, 28), (30, 52, 112), (232, 222, 192), (238, 236, 228)
NAVY = (30, 46, 78)
paper('hl_watch', (512, 128), NAVY, [('WATCH OFFICE', .37, 58, CREAM, 'impact'), ('OCEAN DOCKS  -  ALL DRIVERS REPORT HERE', .76, 22, CREAM, 'arialbd')], CREAM)
paper('hl_crew', (256, 128), NAVY, [('CREW ROOM', .38, 42, CREAM, 'impact'), ('DOCK STAFF ONLY', .74, 22, CREAM, 'arialbd')], CREAM)

# The shift list, typed, with two corrections by hand.
rows = [('GANG', 'DAYS', 'NIGHTS'), ('1  CRANE 3', 'MORALES', 'PIKE'), ('2  CRANE 4', 'OKAFOR', 'DELUCA'), ('3  HOLD', 'BRANNIGAN', 'SOTO'),
        ('4  LASHING', 'NGUYEN', 'WALSH'), ('5  GATE', 'ABBOTT', 'FERRARA'), ('6  TALLY', 'REYES', 'KOWALSKI')]
paper('hl_shift', (512, 512), WHITEP, [('SHIFT LIST  -  WEEK 26, 1992', .08, 34, INK, 'courbd')]
      + [(cell, .22 + .105 * i, 24 if i else 28, BLUE if i == 0 else INK, 'courbd', x)
         for i, row in enumerate(rows) for cell, x in zip(row, (.05, .41, .70))]
      + [('Pike swaps with Soto on Friday', .92, 28, RED, 'segoepr')])
paper('hl_tides', (256, 512), (222, 232, 236), [
    ('TIDES', .08, 44, BLUE, 'impact'), ('OCEAN DOCKS, JUNE', .17, 20, INK, 'arialbd'),
    ('DAY     HIGH     LOW', .27, 22, BLUE, 'courbd')]
    + [('%2d    %02d:%02d   %02d:%02d' % (d, 3 + i, (12 + 41 * i) % 60, 9 + i, (38 + 37 * i) % 60), .36 + .07 * i, 22, INK, 'courbd')
       for i, d in enumerate(range(22, 30))] + [('ALL TIMES LOCAL', .94, 18, INK, 'arialbd')], BLUE)
paper('hl_radio', (256, 256), CREAM, [
    ('RADIO', .12, 40, RED, 'impact'), ('CH 16   CALLING', .30, 24, INK, 'courbd'), ('CH 12   HARBOUR', .43, 24, INK, 'courbd'),
    ('CH  9   TUGS', .56, 24, INK, 'courbd'), ('CH  6   CRANES', .69, 24, INK, 'courbd'), ('LOG EVERY CALL', .86, 24, INK, 'arialbd')], INK)
paper('hl_fuel', (256, 128), (232, 196, 40), [('NO SMOKING', .36, 40, INK, 'impact'), ('WITHIN 30 FEET OF FUEL', .73, 18, INK, 'arialbd')], INK)
paper('hl_found', (256, 64), (250, 244, 214), [('GLOVES FOUND. NONE MATCH.', .52, 22, BLUE, 'segoepr')])
paper('hl_soup', (256, 256), (246, 240, 200), [
    ('Night man -', .17, 30, BLUE, 'segoepr', .08), ("soup's in the fridge.", .40, 24, BLUE, 'segoepr', .08),
    ('Eat it this time.', .62, 24, BLUE, 'segoepr', .08), ('R.', .83, 30, BLUE, 'segoepr', .72)])
paper('hl_keys', (512, 64), (60, 40, 26), [('GATES      SHEDS      CRANES      LAUNCH', .52, 30, CREAM, 'arialbd')], CREAM)
paper('hl_log', (128, 128), WHITEP, [('TALLY BOOK', .14, 17, INK, 'arialbd'), ('40 ft .... 12', .36, 14, BLUE, 'segoepr'),
                                     ('20 ft .... 31', .54, 14, BLUE, 'segoepr'), ('reefer ... 4', .72, 14, BLUE, 'segoepr'), ('short .... 1', .90, 14, RED, 'segoepr')])
for n in range(1, 6):
    paper('hl_no%d' % n, (64, 32), (226, 222, 200), [(('PIKE', 'SOTO', 'REYES', 'WALSH', 'ABBOTT')[n - 1], .52, 15, INK, 'arialbd')])

image = Image.new('RGB', (256, 512), (236, 232, 218))
d = ImageDraw.Draw(image)
image.paste(pictures.state_map((2150, -2650), (2750, -2200), (232, 224)), (12, 12))
d.text((128, 272), 'JUNE 1992', font=font(32), fill=RED, anchor='mm')
for i in range(30):
    d.text((26 + 34 * ((i + 1) % 7), 318 + 34 * ((i + 1) // 7)), str(i + 1), font=font(16), fill=INK, anchor='mm')
d.ellipse((26 + 34 * 5 - 14, 318 + 34 * 3 - 13, 26 + 34 * 5 + 14, 318 + 34 * 3 + 13), outline=RED, width=3)
p.texture('hl_calendar', worn(image, 9))

# The chart of the harbour, from the map of the game, in the colours of a printed chart.
LOW, HIGH_, SIZE = (2100, -2750), (2900, -2150), (1024, 768)
a = np.asarray(pictures.state_map(LOW, HIGH_, SIZE), float)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
COLOURS = ((226, 214, 176), (188, 212, 220), (176, 140, 100), (92, 80, 72))     # land, water, sheds and ships, roads
kinds = [None, b > r + 25, (r > 232) & (g > 232) & (b > 232), (r < 70) & (g < 60) & (b < 60)]
kinds[0] = ~(kinds[1] | kinds[2] | kinds[3])
soft = [np.asarray(Image.fromarray((k * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), float) for k in kinds]
chart = np.array(COLOURS, float)[np.argmax(soft, axis=0)]                        # round edges, not the blocks of the radar
image = Image.fromarray(chart.astype(np.uint8))
d = ImageDraw.Draw(image)
for k in range(1, 8):
    d.line((k * 128, 0, k * 128, 768), fill=(120, 140, 150), width=1)
for k in range(1, 6):
    d.line((0, k * 128, 1024, k * 128), fill=(120, 140, 150), width=1)
water = chart[..., 2] == 220
rng = np.random.default_rng(31)
soundings = []
for _ in range(90):
    x, y = int(rng.uniform(20, 1000)), int(rng.uniform(100, 750))
    under_title = x > 578 and y > 578
    if water[y - 12:y + 12, x - 16:x + 16].all() and not under_title and not any(abs(x - a) < 48 and abs(y - b) < 32 for a, b in soundings):
        soundings.append((x, y))
        d.text((x, y), str(int(rng.integers(4, 19))), font=font(28, 'timesi'), fill=(60, 80, 100), anchor='mm')
d.rectangle((600, 600, 1008, 752), fill=(238, 232, 206), outline=INK, width=4)
d.text((804, 640), 'OCEAN DOCKS', font=font(46, 'timesbd'), fill=INK, anchor='mm')
d.text((804, 686), 'BERTHING PLAN AND SOUNDINGS', font=font(20, 'timesbd'), fill=INK, anchor='mm')
d.text((804, 722), 'DEPTHS IN FATHOMS', font=font(18, 'times'), fill=INK, anchor='mm')
x, y = pictures.on_map(2475, -2395, LOW, HIGH_, SIZE)
d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=RED, outline=WHITEP, width=3)
half = d.textlength('WATCH OFFICE', font=font(32)) / 2 + 14
d.rectangle((x - half, y + 18, x + half, y + 62), fill=(246, 242, 222), outline=RED, width=3)
d.text((x, y + 40), 'WATCH OFFICE', font=font(32), fill=RED, anchor='mm')
for n, (wx, wy) in enumerate(((2300, -2400), (2330, -2600), (2580, -2500), (2700, -2320)), 1):
    cx, cy = pictures.on_map(wx, wy, LOW, HIGH_, SIZE)
    d.ellipse((cx - 20, cy - 20, cx + 20, cy + 20), fill=(238, 232, 206), outline=BLUE, width=4)
    d.text((cx, cy), str(n), font=font(26), fill=BLUE, anchor='mm')
p.texture('hl_chart', worn(image, 4, 4, 3).resize((1024, 1024), Image.LANCZOS))      # the board is 4:3

# ---------------------------------------------------------------------------------------------------------------- the shell
m = flat.Model(p)
front_holes = [(a, b, F - 0.005, F + 2.065) for a, b in DOORS_Y] + [(a, b, SILL, HEAD) for a, b in FRONT]


def band(axis, at, span, facing, holes):
    """A wall in its two paints: green boards below, cream sheet above."""
    m.wall(axis, at, span, F + 1.03, facing, 'hl_green', holes, v=(F, F + 1.03), uv=1.0, base=F)
    m.wall(axis, at, span, H, facing, 'hl_tin', holes, uv=0.8, base=F + 1.03)


band(0, X0, (Y0, CREW), 1, front_holes)
band(0, X0, (CREW + 0.10, Y1), 1, front_holes)
band(1, Y1, (X0, X1), -1, [(a, b, SILL, HEAD) for a, b in LEFT_W])
band(1, Y0, (X0, X1), 1, [(a, b, SILL, HEAD) for a, b in RIGHT_W])
band(0, X1, (Y0, CREW), -1, [])
band(0, X1, (CREW + 0.10, Y1), -1, [])
inner_hole = [(*INNER, F - 0.005, F + 2.065)]
band(1, CREW, (X0, X1), -1, inner_hole)
band(1, CREW + 0.10, (X0, X1), 1, inner_hole)
for a, b in DOORS_Y:
    m.reveal(0, (a, b, F, F + 2.065), OUT, X0, 'hl_paint', floor='concretenewb256')
for a, b in FRONT:
    m.reveal(0, (a, b, SILL, HEAD), OUT, X0, 'hl_paint')
for a, b in LEFT_W:
    m.reveal(1, (a, b, SILL, HEAD), Y1, OUT_LEFT, 'hl_paint')
for a, b in RIGHT_W:
    m.reveal(1, (a, b, SILL, HEAD), OUT_RIGHT, Y0, 'hl_paint')
m.reveal(1, (*INNER, F, F + 2.065), CREW, CREW + 0.10, 'hl_wood')
for y0, y1 in ((Y0, CREW), (CREW + 0.10, Y1)):
    m.rect(2, F, (X0, y0), (X1, y1), 1, 'ws_stationfloor', 0.6, (168, 120), solid=True)
    m.rect(2, H, (X0, y0), (X1, y1), -1, 'concpanel_la', 0.7, (172, 122), solid=True)
m.rect(2, F, (INNER[0], CREW), (INNER[1], CREW + 0.10), 1, 'hl_wood', 1.0, solid=True)
m.make('ar_harbourls_room')

# ---------------------------------------------------------------------------------------------------------------- our things
s = sets.Set(p, 'room', (0, 0, 0), -90, 3)      # facing -90: the set has the axes of the building
q = s.mesh
PAINT, WOOD, STEEL = 'hl_paint', 'hl_wood', 'hl_steel'
DARK, BLACK, CHROME, BRASS, TRIM = (60, 60, 62), (32, 32, 34), (210, 214, 218), (210, 170, 90), (150, 110, 80)


def box(x0, y0, z0, x1, y1, z1, texture=PAINT, colour=(255, 255, 255), solid=False, skip='', tile=1.0):
    q.box((x0, y0, F + z0), (x1, y1, F + z1), texture, colour, tile, solid, skip)


def rod(a, b, radius, texture=STEEL, colour=(255, 255, 255), sides=8, caps=True, end=None):
    q.rod((a[0], a[1], F + a[2]), (b[0], b[1], F + b[2]), radius, texture, colour, sides, caps, end)


def sheet(texture, wall, along, z, width, height, out=0.012, tilt=0.0):
    """A paper or a board on a wall, centred at `along` and z over the floor, readable from the room. wall: the direction
    into the room, and the coordinate of the wall."""
    facing, at = wall
    axis = 0 if facing[1] == 'x' else 1
    sign = 1 if facing[0] == '+' else -1
    normal = np.zeros(3)
    normal[axis] = sign
    right = np.cross((0, 0, 1), normal)
    up = np.array((0.0, 0, 1))
    c, s_ = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    right, up = right * c + up * s_, up * c - right * s_
    middle = np.zeros(3)
    middle[axis], middle[1 - axis], middle[2] = at + sign * out, along, F + z
    corners = [middle + right * i * width / 2 + up * j * height / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    q.face(corners, normal, texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)


front_wall, back_wall, left_wall, right_wall = ('+x', X0), ('-x', X1), ('-y', Y1), ('+y', Y0)
office_side, crew_side = ('+y', CREW + 0.10), ('-y', CREW)


def mug(x, y, z, colour):
    rod((x, y, z), (x, y, z + 0.095), 0.04, PAINT, colour, 10, caps=False)
    rod((x, y, z), (x, y, z + 0.082), 0.036, PAINT, (84, 56, 36), 10)      # the coffee in it
    box(x + 0.038, y - 0.008, z + 0.02, x + 0.062, y + 0.008, z + 0.075, PAINT, colour)


def game(number, x, y, z=0.0, spin=0, solid=True):
    thing = s.game(number, x, y, F + z, spin)
    if solid:
        s.solid_game(thing, x, y)
    return thing


# A rail between the two paints, and two roof beams.
for y0, y1 in ((Y0, CREW), (CREW + 0.10, Y1)):
    box(X1 - 0.025, y0, 1.02, X1, y1, 1.08, WOOD, TRIM, skip='X')
box(X0, CREW + 0.10, 1.02, X0 + 0.025, -1.86, 1.08, WOOD, TRIM, skip='x')
for y in (-1.9, 2.2, 6.1):
    box(X0, y - 0.07, 2.76, X1, y + 0.07, 2.90, WOOD, (130, 100, 80), skip='ZxX')
# Frames around the doors, on the side of the room.
for x_in, (a, b) in ((X0, DOORS_Y[0]), (X0, DOORS_Y[1])):
    box(X0, a - 0.08, 0.0, X0 + 0.02, a, 2.15, WOOD, TRIM, skip='x')
    box(X0, b, 0.0, X0 + 0.02, b + 0.08, 2.15, WOOD, TRIM, skip='x')
    box(X0, a, 2.07, X0 + 0.02, b, 2.15, WOOD, TRIM, skip='x')
for y, sign in ((CREW, -1), (CREW + 0.10, 1)):
    for x0, x1, z0, z1 in ((INNER[0] - 0.08, INNER[0], 0.0, 2.15), (INNER[1], INNER[1] + 0.08, 0.0, 2.15), (INNER[0], INNER[1], 2.07, 2.15)):
        box(x0, min(y, y + 0.02 * sign), z0, x1, max(y, y + 0.02 * sign), z1, WOOD, TRIM)

# ---- the counter, where drivers report
CX0, CX1 = -9.32, X1        # it ends at the wall to the store; the way behind it is at the front wall side
box(CX0 + 0.03, -0.12, 0.06, CX1, 0.15, 0.99, WOOD, (130, 160, 140))                # the front, towards the drivers
for x in np.arange(CX0 + 0.07, CX1 - 0.1, 0.16):
    box(x, -0.14, 0.10, x + 0.09, -0.12, 0.95, WOOD, (148, 178, 156), skip='Y')
box(CX0 + 0.05, -0.10, 0.0, CX1, 0.13, 0.06, STEEL, DARK)
for x in (CX0 + 0.03, CX1 - 0.05):
    box(x, 0.15, 0.0, x + 0.05, 0.47, 0.99, WOOD, (130, 160, 140))
for z in (0.10, 0.52):
    box(CX0 + 0.08, 0.15, z, CX1 - 0.05, 0.46, z + 0.03, WOOD, (150, 120, 92))
box(CX0 - 0.02, -0.19, 0.99, CX1, 0.52, 1.04, WOOD, (190, 150, 115))
q.solid((CX0, -0.16, F), (CX1, 0.50, F + 1.04))
s.occupies((CX0, -0.16, F), (CX1, 0.50, F + 1.04))
for i, colour in enumerate(((160, 56, 44), (60, 90, 140), (60, 90, 140), (80, 120, 80), (60, 90, 140), (200, 170, 70), (60, 90, 140))):
    x = CX0 + 0.20 + 0.085 * i
    box(x, 0.20, 0.55, x + 0.07, 0.43, 0.87, PAINT, colour)                          # binders, a year each
    box(x + 0.012, 0.43, 0.70, x + 0.058, 0.434, 0.80, PAINT, WHITEP, skip='y')
box(CX1 - 0.75, 0.22, 0.55, CX1 - 0.45, 0.42, 0.68, STEEL, (90, 110, 96))           # the cash tin
box(CX0 + 0.3, 0.20, 0.13, CX0 + 0.8, 0.44, 0.34, WOOD, (196, 160, 110))            # a box of forms
rod((-8.0, 0.0, 1.04), (-8.0, 0.0, 1.06), 0.08, STEEL, DARK, 12)                    # the bell
rod((-8.0, 0.0, 1.06), (-8.0, 0.0, 1.115), 0.065, STEEL, BRASS, 12, end=0.02)
for k in range(3):
    box(-7.55 + 0.008 * k, 0.02, 1.04 + 0.006 * k, -7.23 + 0.008 * k, 0.30, 1.046 + 0.006 * k, PAINT, WHITEP)
# the tally book and a pen on a string
q.face([(-9.05, 0.02, F + 1.045), (-8.75, 0.02, F + 1.045), (-8.75, 0.32, F + 1.045), (-9.05, 0.32, F + 1.045)], (0, 0, 1), 'hl_log',
       uv=[(1, 0), (0, 0), (0, 1), (1, 1)], light=1.0)
rod((-8.68, 0.06, 1.052), (-8.66, 0.22, 1.052), 0.008, PAINT, BLUE, 5)

# ---- the keys, on the wall behind the counter
box(X1 - 0.035, 0.72, 1.14, X1, 2.22, 2.08, WOOD, (170, 125, 90), skip='X')
sheet('hl_keys', ('-x', X1 - 0.035), 1.47, 1.98, 1.36, 0.17, out=0.003)
rng = np.random.default_rng(12)
TAGS = ((190, 60, 50), (60, 100, 170), (220, 190, 60), (80, 140, 90), (230, 230, 220))
for row, z in enumerate((1.82, 1.56, 1.30)):
    for i in range(8):
        y = 0.83 + 0.183 * i
        rod((X1 - 0.035, y, z), (X1 - 0.075, y, z), 0.006, STEEL, BRASS, 5)
        if rng.random() < 0.2:
            continue        # a key that somebody has
        x = X1 - 0.062
        for y0, y1, z0, z1 in ((-0.03, 0.03, -0.012, 0.0), (-0.03, 0.03, -0.062, -0.05), (-0.03, -0.018, -0.05, -0.012),
                               (0.018, 0.03, -0.05, -0.012), (-0.008, 0.008, -0.17, -0.062), (0.008, 0.034, -0.17, -0.156),
                               (0.008, 0.028, -0.14, -0.128)):
            box(x - 0.004, y + y0, z + z0, x + 0.004, y + y1, z + z1, PAINT, (236, 204, 110))
        box(x - 0.006, y + 0.036, z - 0.11, x + 0.006, y + 0.076, z - 0.05, PAINT, TAGS[(i + row) % 5])

# ---- the shift list and the calendar, for the people before the counter
box(X1 - 0.03, -2.75, 1.10, X1, -1.35, 2.20, WOOD, (150, 115, 85), skip='X')
sheet('hl_shift', ('-x', X1 - 0.03), -2.05, 1.65, 1.28, 0.96, out=0.004)
sheet('hl_calendar', back_wall, -0.55, 1.62, 0.40, 0.60, tilt=1.5)

# ---- a bench for people who wait, and the gloves that somebody keeps for their owners
BY = CREW + 0.10
for x in (-10.5, -9.75, -9.0):
    box(x - 0.03, BY + 0.04, 0.0, x + 0.03, BY + 0.40, 0.42, STEEL, DARK)
for k in range(3):
    box(-10.62, BY + 0.05 + 0.13 * k, 0.42, -8.88, BY + 0.16 + 0.13 * k, 0.455, WOOD, (205, 165, 120))
q.solid((-10.62, BY, F), (-8.88, BY + 0.44, F + 0.455))
s.occupies((-10.62, BY, F), (-8.88, BY + 0.44, F + 0.455))
box(-10.55, BY, 1.25, -9.0, BY + 0.025, 2.08, WOOD, (160, 125, 95), skip='y')
sheet('hl_found', ('+y', BY + 0.025), -9.78, 1.93, 0.88, 0.22, out=0.004, tilt=-2.0)


def glove(x, z, colour, thumb):
    """A work glove that hangs by its cuff from a nail. thumb: the side of its thumb, 1 or -1 along x."""
    y0, y1 = BY + 0.03, BY + 0.065
    rod((x, BY + 0.02, z + 0.012), (x, BY + 0.07, z + 0.012), 0.008, STEEL, DARK, 5)
    box(x - 0.055, y0, z - 0.07, x + 0.055, y1, z, PAINT, tuple(int(c * 0.7) for c in colour))
    box(x - 0.068, y0, z - 0.165, x + 0.068, y1 + 0.008, z - 0.07, PAINT, colour)
    for i in range(4):
        fx = x - 0.066 + 0.035 * i
        box(fx, y0 + 0.004, z - 0.245 - 0.012 * (i in (1, 2)), fx + 0.029, y1, z - 0.165, PAINT, colour)
    tx = x + thumb * 0.068
    box(min(tx, tx + thumb * 0.035), y0 + 0.004, z - 0.175, max(tx, tx + thumb * 0.035), y1, z - 0.095, PAINT, colour)


for x, z, colour, thumb in ((-10.34, 1.72, (214, 172, 70), 1), (-10.03, 1.66, (168, 108, 66), -1), (-9.72, 1.74, (150, 60, 52), 1),
                            (-9.43, 1.64, (120, 124, 130), 1), (-9.15, 1.70, (214, 172, 70), -1)):
    glove(x, z, colour, thumb)

# ---- the radio desk, under the window to the cranes
def table(x0, y0, x1, y1, top, colour=(215, 180, 140), legs=DARK, modesty=None):
    box(x0, y0, top - 0.04, x1, y1, top, WOOD, colour)
    for x in (x0 + 0.04, x1 - 0.09):
        for y in (y0 + 0.04, y1 - 0.09):
            box(x, y, 0.0, x + 0.05, y + 0.05, top - 0.04, STEEL, legs, skip='zZ')
    q.solid((x0, y0, F), (x1, y1, F + top))
    s.occupies((x0, y0, F), (x1, y1, F + top))


table(-8.78, 6.78, -7.00, 7.31, 0.76)
# The transceiver, with its dial, knobs and loudspeaker, on the right of the operator.
box(-7.62, 6.95, 0.76, -7.08, 7.28, 1.03, STEEL, (120, 132, 120))
box(-7.56, 6.945, 0.93, -7.30, 6.95, 0.99, PAINT, (245, 205, 120))
for i, x in enumerate((-7.52, -7.42, -7.32)):
    rod((x, 6.95, 0.84), (x, 6.925, 0.84), 0.026, STEEL, BLACK, 10)
for k in range(5):
    box(-7.24, 6.942, 0.81 + 0.035 * k, -7.12, 6.95, 0.825 + 0.035 * k, STEEL, BLACK)
rod((-7.14, 7.2, 1.03), (-7.14, 7.2, 1.55), 0.006, STEEL, CHROME, 5)
# The microphone on its foot, the log book, headphones and the desk lamp.
rod((-7.95, 7.04, 0.76), (-7.95, 7.04, 0.785), 0.08, STEEL, BLACK, 12)
rod((-7.95, 7.04, 0.785), (-7.93, 6.99, 0.98), 0.009, STEEL, CHROME, 6)
rod((-7.93, 6.99, 0.98), (-7.92, 6.94, 1.0), 0.03, STEEL, DARK, 10)
box(-8.42, 6.83, 0.76, -8.08, 7.09, 0.785, PAINT, (60, 80, 110))
box(-8.40, 6.85, 0.785, -8.10, 7.07, 0.792, PAINT, WHITEP)
rod((-8.66, 7.12, 0.76), (-8.66, 7.12, 0.775), 0.09, STEEL, (60, 90, 70), 12)
rod((-8.66, 7.12, 0.775), (-8.66, 7.14, 1.10), 0.01, STEEL, (60, 90, 70), 6)
rod((-8.66, 7.14, 1.10), (-8.55, 6.98, 1.05), 0.03, STEEL, (60, 90, 70), 10, end=0.085)
for x in (-7.80, -7.66):
    rod((x, 6.86, 0.76), (x, 6.86, 0.80), 0.045, PAINT, BLACK, 10)
box(-7.80, 6.85, 0.80, -7.66, 6.87, 0.815, PAINT, BLACK)
mug(-8.62, 6.90, 0.76, (60, 90, 140))
game(2356, -7.90, 5.96)
sheet('hl_radio', left_wall, -7.95, 1.66, 0.55, 0.55)
sheet('hl_tides', left_wall, -7.30, 1.72, 0.42, 0.63, tilt=-1.0)

# ---- the chart of the harbour, over a chest for the rolled charts
sheet('hl_chart', back_wall, 4.40, 1.88, 2.56, 1.92, out=0.028)
box(X1 - 0.02, 3.09, 0.89, X1, 5.71, 2.87, WOOD, (120, 90, 65), skip='X')
box(-7.45, 3.20, 0.0, X1, 5.00, 0.84, WOOD, (170, 130, 95), solid=True, skip='X')
s.occupies((-7.45, 3.20, F), (X1, 5.00, F + 0.84))
for k in range(5):
    z = 0.07 + 0.15 * k
    box(-7.462, 3.26, z, -7.45, 4.94, z + 0.12, WOOD, (205, 165, 120), skip='X')
    rod((-7.475, 3.92, z + 0.06), (-7.475, 4.28, z + 0.06), 0.008, STEEL, BRASS, 5)
for y0, y1, x, colour in ((3.3, 4.15, -7.25, WHITEP), (3.5, 4.3, -7.14, (222, 208, 170)), (4.35, 4.9, -7.2, (200, 215, 225))):
    rod((x, y0, 0.885), (x, y1, 0.885), 0.042, PAINT, colour, 8)

# ---- the plan table in the middle: the berths of the week under a sheet of glass
table(-9.85, 2.80, -8.65, 3.80, 0.90, (185, 145, 110))
q.face([(-9.77, 2.88, F + 0.903), (-8.73, 2.88, F + 0.903), (-8.73, 3.72, F + 0.903), (-9.77, 3.72, F + 0.903)], (0, 0, 1), 'hl_chart',
       uv=[(0.98, 0.98), (0.98, 0.1), (0.05, 0.1), (0.05, 0.98)], light=1.0)
for x, y, colour in ((-9.5, 3.1, RED), (-9.2, 3.45, BLUE), (-8.95, 3.2, (220, 180, 50)), (-9.6, 3.55, (60, 130, 80))):
    box(x - 0.07, y - 0.025, 0.903, x + 0.07, y + 0.025, 0.93, PAINT, colour)    # little ships for the berths
mug(-8.80, 3.65, 0.90, WHITEP)
for k in range(4):
    box(-9.75 + 0.004 * k, 2.86, 0.905 + 0.012 * k, -9.50 + 0.004 * k, 3.02, 0.915 + 0.012 * k, PAINT, (222, 208, 170))

# ---- the watch desk, which looks out over the water
table(X0 + 0.03, 4.72, -10.66, 6.48, 0.76)
for y0, y1 in ((4.80, 5.02),):
    box(-11.05, y0, 0.76, -10.77, y1, 0.80, PAINT, (40, 70, 60))           # a tray with papers
    box(-11.03, y0 + 0.02, 0.80, -10.79, y1 - 0.02, 0.83, PAINT, WHITEP)
# the telephone, with its cord
box(-10.98, 6.08, 0.76, -10.76, 6.34, 0.83, PAINT, (150, 40, 34))
box(-10.93, 6.06, 0.845, -10.84, 6.36, 0.885, PAINT, (130, 32, 28))
for y in (6.08, 6.30):
    box(-10.935, y, 0.83, -10.835, y + 0.04, 0.85, PAINT, (130, 32, 28))
q.face([(-10.95, 5.40, F + 0.763), (-10.72, 5.40, F + 0.763), (-10.72, 5.76, F + 0.763), (-10.95, 5.76, F + 0.763)], (0, 0, 1), PAINT, WHITEP)
rod((-10.76, 5.85, 0.77), (-10.80, 5.99, 0.77), 0.007, PAINT, BLUE, 5)
game(2356, -9.92, 5.60, 0.0, 90)
# Binoculars on the sill, and a thermos on the desk.
for y in (5.18, 5.26):
    rod((X0 - 0.04, y, 1.11), (X0 + 0.07, y, 1.11), 0.034, PAINT, BLACK, 10, end=0.028)
box(X0 - 0.01, 5.19, 1.10, X0 + 0.03, 5.25, 1.12, PAINT, BLACK)
rod((-11.08, 5.72, 0.76), (-11.08, 5.72, 1.0), 0.05, STEEL, (80, 130, 90), 12)
rod((-11.08, 5.72, 1.0), (-11.08, 5.72, 1.06), 0.035, STEEL, CHROME, 12)

# ---- between the windows: files and water. Under a window: the radiator.
game(2007, -11.03, 3.35, 0.0, 90)
game(1808, -11.02, 4.28, 0.0, 90)
rod((X0 + 0.01, 3.35, 2.15), (X0 + 0.055, 3.35, 2.15), 0.21, PAINT, WHITEP, 16)       # the clock
rod((X0 + 0.055, 3.35, 2.15), (X0 + 0.062, 3.35, 2.15), 0.015, PAINT, BLACK, 8)
box(X0 + 0.056, 3.344, 2.15, X0 + 0.06, 3.356, 2.31, PAINT, BLACK)
box(X0 + 0.056, 3.355, 2.144, X0 + 0.06, 3.465, 2.156, PAINT, BLACK)
for i in range(12):
    t = i * math.pi / 6
    y, z = 3.35 + 0.17 * math.sin(t), 2.15 + 0.17 * math.cos(t)
    box(X0 + 0.055, y - 0.008, z - 0.008, X0 + 0.058, y + 0.008, z + 0.008, PAINT, BLACK)
for k in range(12):
    y = 1.14 + 0.12 * k
    box(X0 + 0.05, y, 0.12, X0 + 0.14, y + 0.075, 0.72, PAINT, (196, 190, 170))
for z in (0.14, 0.66):
    rod((X0 + 0.095, 1.12, z), (X0 + 0.095, 2.58, z), 0.025, PAINT, (176, 170, 150), 8)
q.solid((X0, 1.1, F), (X0 + 0.15, 2.6, F + 0.72))
s.occupies((X0, 1.1, F), (X0 + 0.15, 2.6, F + 0.72))
# A life ring on the wall to the store, and a lamp of a ship.
for i in range(16):
    a0, a1 = i * math.pi / 8, (i + 1) * math.pi / 8
    colour = (214, 70, 40) if i % 4 in (0, 1) else WHITEP
    points = [(X1 - 0.07, 6.55 + r * math.cos(t), F + 1.75 + r * math.sin(t)) for r, t in ((0.22, a0), (0.34, a0), (0.34, a1), (0.22, a1))]
    q.face(points, (-1, 0, 0), PAINT, colour)
    for r, out in ((0.34, 1), (0.22, -1)):
        ring = [(x, 6.55 + r * math.cos(t), F + 1.75 + r * math.sin(t)) for x, t in ((X1, a0), (X1 - 0.07, a0), (X1 - 0.07, a1), (X1, a1))]
        q.face(ring, (0, out * math.cos((a0 + a1) / 2), out * math.sin((a0 + a1) / 2)), PAINT, colour)

# ---------------------------------------------------------------------------------------------------------------- the crew room
# Lockers along the wall to the store. The second one stands open, with a jacket in it.
LX = X1 - 0.48
for n in range(5):
    y0 = -6.62 + 0.40 * n
    y1 = y0 + 0.39
    if n == 1:
        box(LX + 0.44, y0, 0.08, X1, y1, 1.88, STEEL, (100, 110, 118), skip='X')
        for y in (y0, y1 - 0.015):
            box(LX, y, 0.08, X1 - 0.04, y + 0.015, 1.88, STEEL, (120, 140, 150))
        box(LX, y0, 0.08, X1, y1, 0.10, STEEL, (90, 100, 108))
        box(LX, y0, 1.86, X1, y1, 1.88, STEEL, (120, 140, 150))
        box(LX + 0.01, y0 + 0.015, 1.55, X1 - 0.05, y1 - 0.015, 1.565, STEEL, (100, 110, 118))
        box(LX + 0.10, y0 + 0.07, 0.75, LX + 0.30, y1 - 0.07, 1.48, PAINT, (215, 110, 40))     # the jacket
        box(LX + 0.095, y0 + 0.07, 1.05, LX + 0.10, y1 - 0.07, 1.10, PAINT, (225, 228, 200))
        box(LX + 0.06, y0 + 0.08, 0.10, LX + 0.32, y1 - 0.08, 0.26, PAINT, (90, 66, 44))       # boots
        box(LX - 0.34, y0, 0.10, LX, y0 + 0.02, 1.86, STEEL, (132, 154, 166))                   # the open door
        sheet('hl_no2', ('+y', y0 + 0.02), LX - 0.17, 1.66, 0.20, 0.10, out=0.003)
    else:
        box(LX, y0, 0.08, X1, y1, 1.88, STEEL, (132, 154, 166), skip='X')
        for k in range(3):
            box(LX - 0.006, y0 + 0.08, 1.45 + 0.05 * k, LX, y1 - 0.08, 1.475 + 0.05 * k, STEEL, (52, 60, 66), skip='X')
        box(LX - 0.02, y0 + 0.30, 0.95, LX, y0 + 0.34, 1.08, STEEL, CHROME, skip='X')
        sheet('hl_no%d' % (n + 1), ('-x', LX), y0 + 0.195, 1.70, 0.22, 0.11, out=0.005, tilt=(-3, 0, 2, 0, -1)[n])
box(LX + 0.03, -6.62, 0.0, X1, -4.63, 0.08, STEEL, DARK, skip='X')
q.solid((LX, -6.62, F), (X1, -4.63, F + 1.88))
s.occupies((LX, -6.62, F), (X1, -4.63, F + 1.88))
box(LX + 0.12, -5.3, 1.88, X1 - 0.05, -4.9, 2.08, WOOD, (190, 150, 105))          # a box on top
rod((LX + 0.22, -5.8, 1.88), (LX + 0.22, -5.8, 1.98), 0.13, PAINT, (225, 185, 40), 12, end=0.08)   # a hard hat
rod((LX + 0.22, -5.8, 1.885), (LX + 0.22, -5.8, 1.895), 0.16, PAINT, (225, 185, 40), 12)

# The corner with the coffee: a cupboard, the old machine, a kettle, and a small fridge with the note.
box(-8.48, Y0, 0.0, -7.54, Y0 + 0.52, 0.86, WOOD, (150, 170, 150), skip='y')
box(-8.51, Y0, 0.86, -7.52, Y0 + 0.56, 0.90, STEEL, (190, 192, 196))
for x0 in (-8.44, -7.99):
    box(x0, Y0 + 0.52, 0.08, x0 + 0.40, Y0 + 0.535, 0.80, WOOD, (170, 190, 168), skip='y')
    box(x0 + 0.17, Y0 + 0.535, 0.62, x0 + 0.23, Y0 + 0.555, 0.66, STEEL, DARK)
q.solid((-8.51, Y0, F), (-7.52, Y0 + 0.56, F + 0.90))
s.occupies((-8.51, Y0, F), (-7.52, Y0 + 0.56, F + 0.90))
game(2500, -8.20, Y0 + 0.24, 0.90, 180, solid=False)
box(-8.30, Y0 + 0.40, 0.901, -8.05, Y0 + 0.52, 0.905, PAINT, (120, 90, 62))        # what it spills
box(-8.36, Y0 + 0.06, 1.24, -8.14, Y0 + 0.075, 1.30, PAINT, (176, 176, 160))        # tape on the wall that holds its cord
rod((-7.78, Y0 + 0.25, 0.90), (-7.78, Y0 + 0.25, 1.10), 0.085, STEEL, (200, 204, 210), 12, end=0.06)
for x, y, colour in ((-7.97, 0.40, (190, 60, 50)), (-7.62, 0.42, WHITEP), (-7.93, 0.14, (60, 90, 140))):
    mug(x, Y0 + y, 0.90, colour)
sheet('hl_fuel', right_wall, -7.95, 1.95, 0.56, 0.28)
box(-7.47, Y0, 0.0, -6.92, Y0 + 0.56, 1.22, PAINT, (226, 222, 204), skip='y')
box(-7.44, Y0 + 0.56, 0.04, -6.95, Y0 + 0.585, 0.82, PAINT, (236, 232, 214), skip='y')
box(-7.44, Y0 + 0.56, 0.85, -6.95, Y0 + 0.585, 1.19, PAINT, (236, 232, 214), skip='y')
for z0, z1 in ((0.52, 0.76), (0.90, 1.08)):
    box(-7.42, Y0 + 0.585, z0, -7.39, Y0 + 0.615, z1, STEEL, CHROME)
q.solid((-7.47, Y0, F), (-6.92, Y0 + 0.6, F + 1.22))
s.occupies((-7.47, Y0, F), (-6.92, Y0 + 0.6, F + 1.22))
sheet('hl_soup', ('+y', Y0 + 0.585), -7.17, 0.62, 0.30, 0.225, out=0.004, tilt=4.0)

# The table with its two folding chairs, a deck of cards, a newspaper and a lunch tin.
table(-10.85, -6.42, -9.95, -5.62, 0.76, (205, 200, 180))
game(1810, -9.42, -6.02, 0.0, -90)
game(1810, -10.40, -6.82, 0.0, 180)
box(-10.74, -6.00, 0.76, -10.44, -5.76, 0.87, STEEL, (190, 60, 50))
rod((-10.68, -5.88, 0.87), (-10.50, -5.88, 0.87), 0.012, STEEL, CHROME, 6)
for k, (x, y) in enumerate(((-10.22, -5.92), (-10.13, -5.98), (-10.18, -5.84))):
    box(x, y, 0.761 + 0.002 * k, x + 0.065, y + 0.095, 0.763 + 0.002 * k, PAINT, WHITEP)
mug(-10.35, -6.24, 0.76, (190, 60, 50))

# Jackets and a cap on hooks, with boots below, between the door and the wall to the office.
box(X0, -4.45, 1.66, X0 + 0.025, -3.55, 1.76, WOOD, TRIM, skip='x')
for y, colour in ((-4.28, (215, 110, 40)), (-3.98, (50, 62, 92))):
    rod((X0 + 0.02, y, 1.71), (X0 + 0.09, y, 1.71), 0.012, STEEL, CHROME, 6)
    for z0, z1, half in ((1.45, 1.70, 0.10), (0.98, 1.45, 0.14)):
        box(X0 + 0.02, y - half, z0, X0 + 0.12, y + half, z1, PAINT, colour, skip='x')
    for side in (-1, 1):
        rod((X0 + 0.08, y + 0.12 * side, 1.43), (X0 + 0.08, y + 0.19 * side, 0.93), 0.042, PAINT, colour, 8)
    box(X0 + 0.12, y - 0.14, 1.15, X0 + 0.124, y + 0.14, 1.20, PAINT, (225, 228, 200), skip='x')
    box(X0 + 0.12, y - 0.008, 1.0, X0 + 0.123, y + 0.008, 1.45, PAINT, DARK, skip='x')
rod((X0 + 0.02, -3.68, 1.71), (X0 + 0.12, -3.68, 1.71), 0.012, STEEL, CHROME, 6)
rod((X0 + 0.10, -3.68, 1.60), (X0 + 0.10, -3.68, 1.66), 0.095, PAINT, (130, 36, 34), 12)      # a knitted cap
rod((X0 + 0.10, -3.68, 1.66), (X0 + 0.10, -3.68, 1.75), 0.09, PAINT, (160, 48, 44), 12, end=0.035)
for y in (-4.33, -4.15, -3.90, -3.72):
    box(X0 + 0.05, y - 0.06, 0.0, X0 + 0.33, y + 0.06, 0.11, PAINT, (58, 42, 28))
    box(X0 + 0.05, y - 0.055, 0.11, X0 + 0.17, y + 0.055, 0.34, PAINT, (66, 48, 32))
sheet('hl_calendar', ('-y', CREW), -10.2, 1.62, 0.36, 0.54, tilt=-2.0)
# a mat inside each street door
for a, b in DOORS_Y:
    box(X0 + 0.02, a - 0.04, 0.0, X0 + 0.62, b + 0.04, 0.012, 'mp_motel_carpet1', (120, 112, 100), skip='z')
q.make()

sets.ceiling_lamps(p, (-9.1, 2.0, F), 0, ceiling=2.90, columns=3, spacing=(3.3, 2.0), style='panel')
sets.ceiling_lamps(p, (-9.1, -5.4, F), 0, ceiling=2.90, columns=1, style='panel')

# ---------------------------------------------------------------------------------------------------------------- the windows
# One sash for each painted pane: a white wooden frame with its bars, and the glass of the game.
w = sets.Set(p, 'sashes', (0, 0, 0), -90, 4)
sash, pane = w.mesh, sets.Mesh(w)
WHITEW = (226, 228, 220)


def window(axis, a, b, at):
    """A window in a wall that goes along the other axis. at: the depth of the glass."""
    def box_(s0, s1, z0, z1, d=0.022):
        low, high = [0, 0, z0], [0, 0, z1]
        low[axis], high[axis] = at - d, at + d
        low[1 - axis], high[1 - axis] = s0, s1
        sash.box(tuple(low), tuple(high), PAINT, WHITEW)

    box_(a, a + 0.045, SILL, HEAD)
    box_(b - 0.045, b, SILL, HEAD)
    box_(a + 0.045, b - 0.045, SILL, SILL + 0.05)
    box_(a + 0.045, b - 0.045, HEAD - 0.045, HEAD)
    for k in (1, 2):
        x = a + (b - a) * k / 3
        box_(x - 0.009, x + 0.009, SILL + 0.05, HEAD - 0.045, 0.014)
    box_(a + 0.045, b - 0.045, (SILL + HEAD) / 2 - 0.009, (SILL + HEAD) / 2 + 0.009, 0.012)
    ring = [[0, 0, 0] for _ in range(4)]
    for point, (s_, z) in zip(ring, ((a, SILL), (b, SILL), (b, HEAD), (a, HEAD))):
        point[axis], point[1 - axis], point[2] = at, s_, z
    normal = [0, 0, 0]
    normal[axis] = 1
    pane.face(ring, normal, 'a51_glass', fit=True)
    low, high = [0, 0, SILL], [0, 0, HEAD]
    low[axis], high[axis] = at - 0.02, at + 0.02
    low[1 - axis], high[1 - axis] = a, b
    sash.solid(low, high, 45)


for a, b in FRONT:
    window(0, a, b, -11.35)
    sash.box((X0, a - 0.05, SILL - 0.045), (X0 + 0.09, b + 0.05, SILL), WOOD, (190, 150, 110))
for a, b in LEFT_W:
    window(1, a, b, 7.43)
    sash.box((a - 0.05, Y1 - 0.09, SILL - 0.045), (b + 0.05, Y1, SILL), WOOD, (190, 150, 110))
for a, b in RIGHT_W:
    window(1, a, b, -7.40)
    sash.box((a - 0.05, Y0, SILL - 0.045), (b + 0.05, Y0 + 0.09, SILL), WOOD, (190, 150, 110))
sash.make()
pane.make(glass=True)

# ---------------------------------------------------------------------------------------------------------------- outside
# A concrete stoop with two steps before both doors, white casings over what is left of the painted doors, and two signs.
o = sets.Set(p, 'outside', (0, 0, 0), -90, 5)
out = sets.Mesh(o)
for x0, x1, top in ((-12.25, OUT, F), (-12.55, -12.25, F - 0.19), (-12.85, -12.55, F - 0.38)):
    out.box((x0, -6.25, G - 0.05), (x1, -0.25, top), 'concretenewb256', (190, 188, 180), 1.5, skip='z')
    out.solid((x0, -6.25, G - 0.05), (x1, -0.25, top))
for n, ((a, b), painted) in enumerate(zip(DOORS_Y, ((-1.87, -0.74), (-5.63, -4.50)))):
    for y0, y1, z0, z1 in ((painted[0], a, F, F + 2.19), (b, painted[1], F, F + 2.19), (a, b, F + 2.065, F + 2.19)):
        out.box((OUT - 0.028, y0, z0), (OUT, y1, z1), PAINT, (214, 216, 212), skip='X')
    middle = (a + b) / 2
    half, high = ((0.80, 0.40), (0.52, 0.52))[n]
    z = F + 2.27
    out.box((OUT - 0.04, middle - half - 0.02, z - 0.02), (OUT, middle + half + 0.02, z + high + 0.02), PAINT, (60, 60, 62), skip='X')
    out.face([(OUT - 0.043, middle + half, z), (OUT - 0.043, middle - half, z), (OUT - 0.043, middle - half, z + high),
              (OUT - 0.043, middle + half, z + high)], (-1, 0, 0), ('hl_watch', 'hl_crew')[n], uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
# between the doors: a red post box for the drivers' papers
out.box((OUT - 0.14, -3.55, F + 0.95), (OUT, -3.15, F + 1.45), PAINT, (160, 48, 36), skip='X')
out.box((OUT - 0.145, -3.49, F + 1.31), (OUT - 0.14, -3.21, F + 1.34), PAINT, (40, 30, 28), skip='X')
out.box((OUT - 0.17, -3.57, F + 1.45), (OUT, -3.13, F + 1.49), PAINT, (120, 36, 28), skip='X')
sign = p.wall_sign([out.part()], (0, 0, 0), name='ar_harbourls_stoop')
sign.collision.boxes += out.collision.boxes
p.sets.remove(o.note)

front_door = p.door('steel', (-11.355, DOORS_Y[0][0] - 0.03, F), 90, (-95, 95))
crew_door = p.door('steel', (-11.355, DOORS_Y[1][0] - 0.03, F), 90, (-95, 95))
p.door('panel', (INNER[0] - 0.03, CREW + 0.05, F), 0, (-95, 95))

# ---------------------------------------------------------------------------------------------------------------- the shed
holes = [((OUT - 0.19, a, F - 0.005), (OUT + 0.2, b, F + 2.065)) for a, b in DOORS_Y]
holes += [((OUT - 0.19, a, SILL), (OUT + 0.2, b, HEAD)) for a, b in FRONT]
holes += [((a, OUT_LEFT - 0.2, SILL), (b, OUT_LEFT + 0.2, HEAD)) for a, b in LEFT_W]
holes += [((a, OUT_RIGHT - 0.2, SILL), (b, OUT_RIGHT + 0.2, HEAD)) for a, b in RIGHT_W]
parts = []
for part in building.parts:
    for low, high in holes:
        part = cut.part(part, low, high)
    parts.append(part)
solid = building.collision
for low, high in [((OUT + 0.03, OUT_RIGHT + 0.03, F - 0.02), (X1, OUT_LEFT - 0.03, H + 0.02))] + holes:
    solid = cut.collision(solid, low, high)
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid, building.number, building.quaternion)
p.model(ours, 'ar_harbourls_shed')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))

# ---------------------------------------------------------------------------------------------------------------- the zone
ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))
centre = p.world(((X0 + X1) / 2, (Y0 + Y1) / 2, 0))[0]
half_x, half_y = (X1 - X0) / 2 + 0.1, (Y1 - Y0) / 2 + 0.1
p.ini = '''[Indoor.HarbourLS]
; the end of a shed that never had an enex; the box is turned with the shed
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
Rotation=%.1f
NameText=Ocean Docks Watch Office
Sky=4
Windows=1
''' % (centre[0] - half_x, centre[1] - half_y, building.position[2] + F - 0.4, centre[0] + half_x, centre[1] + half_y,
       building.position[2] + H + 0.2, ANGLE)

# ---------------------------------------------------------------------------------------------------------------- the people
h = life.Home(p)
for name, x, y, z in (('street', -14.6, -1.31, G), ('stoop', -11.9, -1.31, F), ('inside', -10.5, -1.31, F), ('lobby', -10.15, -0.75, F),
                      ('gap', -10.2, 1.05, F), ('mid', -10.35, 2.45, F), ('far', -10.35, 3.9, F), ('north', -9.3, 4.5, F),
                      ('radios', -9.0, 5.7, F), ('by_radio', -9.0, 6.15, F), ('by_desk', -10.2, 4.3, F), ('by_table', -9.7, -5.15, F), ('clerk', -9.7, 1.15, F), ('door_o', -7.78, -2.6, F), ('door_i', -7.78, -4.4, F),
                      ('crew', -8.75, -5.2, F), ('coffee', -8.3, -5.9, F)):
    h.point(name, x, y, z)
h.link('street', 'stoop', 'inside', 'lobby', 'gap', 'mid', 'far', 'north', 'radios')
h.link('gap', 'clerk')
h.link('radios', 'by_radio')
h.link('far', 'by_desk')
h.link('crew', 'by_table')
h.link('lobby', 'door_o', 'door_i', 'crew', 'coffee')
for name, point, at, look, action in (
        ('counter', 'clerk', (-8.3, 1.05), (0, -1), 'stand'),
        ('desk', 'by_desk', (-9.9, 5.60), (-1, 0), 'at_table'),
        ('radio', 'by_radio', (-7.90, 5.94), (0, 1), 'at_table'),
        ('window', 'radios', (-9.55, 6.75), (0, 1), 'look'),
        ('chart', 'north', (-8.0, 4.45), (1, 0), 'look'),
        ('report', 'lobby', (-8.5, -0.7), (0, 1), 'talk'),
        ('bench', 'lobby', (-9.6, CREW + 0.36), (0, 1), 'sit'),
        ('table', 'by_table', (-9.42, -6.02), (-1, 0), 'eat'),
        ('coffee', 'coffee', (-8.15, -6.3), (0, -1), 'wash')):
    h.spot(name, point, at, look, action, F, up=0.08 if action in ('sit', 'at_table', 'eat') else 0.0)
h.away(-20.0, 17.0, G)
h.away(-20.0, -19.0, G)
h.person(17, 'man', {7: 'counter', 9: 'desk', 11: 'radio', 12: 'table', 13: 'counter', 15: 'chart', 17: 'desk', 19: 'out'})   # the day man
h.person(71, 'man', {19: 'radio', 22: 'window', 23: 'coffee', 0: 'desk', 2: 'table', 3: 'radio', 5: 'window', 7: 'out'})      # the night man
h.person(27, 'man', {6: 'bench', 7: 'out', 10: 'table', 11: 'out', 13: 'table', 14: 'out', 18: 'report', 19: 'out'})            # a docker

# ---------------------------------------------------------------------------------------------------------------- what must work
p.street = p.world((-14.6, -1.31, G + 0.4))[0]
for a, b in DOORS_Y:
    p.opening((OUT, a, F - 0.005), (X0, b, F + 2.065), 0)
for a, b in FRONT:
    p.opening((OUT, a, SILL), (X0, b, HEAD), 0)
for a, b in LEFT_W:
    p.opening((a, Y1, SILL), (b, SEEN_LEFT, HEAD))
for a, b in RIGHT_W:
    p.opening((a, SEEN_RIGHT, SILL), (b, Y0, HEAD))
spot = lambda x, y: p.world((x, y, F + 0.1))[0]
p.goals = {'inside the office door': spot(-10.5, -1.31), 'inside the crew door': spot(-10.5, -5.07), 'behind the counter': spot(-8.6, 1.15),
           'at the radio': spot(-9.0, 6.2), 'at the watch desk': spot(-9.5, 5.0), 'at the chart': spot(-8.0, 4.4), 'at the keys': spot(-7.3, 1.6),
           'at the lockers': spot(-7.9, -5.2), 'at the coffee': spot(-8.0, -6.2), 'at the bench': spot(-9.7, -2.5)}
eye = lambda x, y: p.world((x, y, F + 1.65))[0]
EYES = [eye(*v) for v in ((-10.2, -1.31), (-10.3, 1.4), (-9.5, 5.8), (-10.1, 3.9), (-9.3, -2.2), (-10.2, -5.07), (-8.6, -5.6), (-9.6, -4.4), (-9.0, 6.3))]


VIEWS = {  # name: (eye, target)
    'street': ((-20.0, -8.0, F + 2.6), (-11.4, -1.0, F + 1.0)),
    'doors': ((-16.5, -3.0, F + 1.1), (-11.4, -3.0, F + 1.2)),
    'entry': ((-10.6, -1.2, F + 1.65), (-7.0, -1.2, F + 1.2)),
    'counter': ((-10.9, -2.6, F + 1.75), (-7.4, 1.8, F + 1.0)),
    'keys': ((-10.2, 0.9, F + 1.65), (-6.9, 1.7, F + 1.4)),
    'watch': ((-10.3, 1.4, F + 1.75), (-8.6, 6.5, F + 0.8)),
    'radio': ((-9.6, 4.6, F + 1.65), (-7.6, 7.2, F + 0.9)),
    'chart': ((-10.5, 4.4, F + 1.65), (-6.9, 4.4, F + 1.35)),
    'desk': ((-8.0, 5.4, F + 1.7), (-11.3, 5.5, F + 0.9)),
    'south': ((-8.2, 6.6, F + 1.85), (-10.4, 0.5, F + 0.8)),
    'bench': ((-9.4, -0.8, F + 1.6), (-9.8, -3.4, F + 1.0)),
    'crew': ((-8.0, -3.9, F + 1.75), (-10.6, -6.6, F + 0.6)),
    'lockers': ((-10.3, -4.6, F + 1.65), (-7.0, -6.2, F + 0.9)),
    'hooks': ((-8.4, -5.3, F + 1.65), (-11.3, -3.9, F + 0.9)),
    'coffee': ((-8.3, -4.8, F + 1.65), (-7.7, -7.3, F + 0.9)),
}


SEATS = {'radio_chair': (-7.90, 6.35), 'desk_chair': (-10.3, 5.60), 'crew_table': (-10.0, -6.2), 'bench_seat': (-9.75, -3.0)}


def above(at):
    x, y = at
    return scene.picture(p.things(), p.world((x, y, F + 3.6))[0], p.world((x + 0.01, y, F))[0], (800, 800), 45,
                         cut=p.building.position[2] + F + 2.0, up=tuple(p.world((1, 0, 0))[0] - p.world((0, 0, 0))[0]))


def shot(name, size=(1600, 1000), fov=75):
    e, t = VIEWS[name]
    return scene.picture(p.things(), p.world(e)[0], p.world(t)[0], size, fov if name not in ('street', 'doors') else 60)


if __name__ == '__main__':
    folder = p.save()
    if 'pictures' not in sys.argv[1:]:
        problems = sets.clashes(p) + p.check(EYES) + h.check()
        print('\n'.join(problems) or 'every check passed')
        folder = p.save()
    print(folder)
    sheet_ = Image.new('RGB', (1600, 1000))
    for i, name in enumerate(('street', 'watch', 'counter', 'crew')):
        sheet_.paste(shot(name, (800, 500)), ((i % 2) * 800, (i // 2) * 500))
    sheet_.save(os.path.join(folder, 'progress.png'))
    if 'views' in sys.argv[1:]:
        os.makedirs(os.path.join(folder, 'views'), exist_ok=True)
        for name in VIEWS:
            shot(name).save(os.path.join(folder, 'views', name + '.png'))
        top = p.world((-9.1, 0.0, F + 24))[0]
        plan = scene.picture(p.things(), top, p.world((-9.09, 0.0, F))[0], (1600, 1000), 36, cut=p.building.position[2] + H - 0.1,
                             up=tuple(p.world((1, 0, 0))[0] - p.world((0, 0, 0))[0]))
        plan.save(os.path.join(folder, 'views', 'plan.png'))
        seats = Image.new('RGB', (1600, 1600))
        for i, at in enumerate(SEATS.values()):
            seats.paste(above(at), ((i % 2) * 800, (i // 2) * 800))
        seats.save(os.path.join(folder, 'views', 'seats.png'))
