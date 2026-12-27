"""The betting shop of Montgomery (Inside Track), with the whole room GENOTB of the game inside its own building.

The room fits the building almost exactly, without a turn: its door comes to the street door of the building. So the cashiers,
the betting machines, the queue rails, the back office with the safe and the ledges for the slips stay where they were. The
blue paint and the bright mural are stained brown by years of smoke, and men who have been here since the morning sit on
folding chairs in front of the screens.

Catalina's robbery of this shop (script CAT4) stays in the old room, as the game made it. While it runs, the add-on brings the
teleport back and locks our door (p.mission_door)."""
import math
import os
import struct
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
from place import Place, bend, lower_ceiling

p = Place('BettingMontgomery', 'sw_block11', (1289, 271), 18160)

# ---------------------------------------------------------------------------------------------- the room of the game
OLD_FLOOR = 1003.18
room = [t for t in p.interior(826, 6, 1004, 22, 3) if 815 < t.position[0] < 840 and -5 < t.position[1] < 15]
room = [t for t in room if t.name != 'gen_doorshop3']  # the door of the room: the building has its own
FL = -4.42  # the floor of the room in the frame of the building, 8 cm above the pavement
OFFSET = np.array((-818.385, -22.9, FL - OLD_FLOOR))  # interior point + OFFSET = point of the building
DOOR_Y = -15.48  # the middle of the street door

# The ceiling, 4.07 m above the floor, comes 12 cm down, so that it stays under the roof.
lower = lower_ceiling(OLD_FLOOR, 1.2, 4.08, 3.95)
for i, thing in enumerate(room):
    if thing.name in ('gen_otb', 'otb_glass', 'gen_otb_bits'):
        room[i] = bend(thing, lower)
    else:
        thing.position = lower(thing.position[None])[0]
# In the old room, the chair at the table of the back room stands with its side to the table.
for i, thing in enumerate(room):
    if thing.name == 'cj_foldchair':
        middle = thing.world((np.min([q.v.min(0) for q in thing.parts], 0) + np.max([q.v.max(0) for q in thing.parts], 0)) / 2)
        room[i] = scene.move([thing], 90, middle, middle)[0]
moved = p.put(room, 0, (835.0, 7.42, OLD_FLOOR), (835.0 + OFFSET[0], DOOR_Y, FL))
shell = next(t for t in moved if t.name == 'gen_otb')


def L(x, y, z=0.0):
    """A point of the old room, at z metres above its floor, in the frame of the building."""
    return (x + OFFSET[0], y + OFFSET[1], FL + z)


def W(x, y, z=0.0):
    return p.world(L(x, y, z))[0]


# The model has lights of another room in it, more than 100 m away from this one. In the street they would glow in the air.
def keep_effects(part, keep):
    """The part with only the effects whose point, in the coordinates of the model, passes keep()."""
    extension, out, o = part.extension, b'', 0
    while o < len(extension):
        kind, size, version = struct.unpack_from('<3I', extension, o)
        body = extension[o + 12:o + 12 + size]
        if kind == dff.EFFECTS:
            count, q, kept = struct.unpack_from('<I', body)[0], 4, []
            for _ in range(count):
                length = 20 + struct.unpack_from('<I', body, q + 16)[0]
                if keep(np.array(struct.unpack_from('<3f', body, q))):
                    kept.append(body[q:q + length])
                q += length
            body = struct.pack('<I', len(kept)) + b''.join(kept)
        out += struct.pack('<3I', kind, len(body), version) + body
        o += 12 + size
    return out


for q in shell.parts:
    low, high = q.v.min(0) - 1, q.v.max(0) + 1
    q.extension = keep_effects(q, lambda point: ((point > low) & (point < high)).all())
    q.extension = dff.hide_glow_behind_walls(q)

# The dark porch behind the old door goes, and the doorway stays.
PORCH = (L(834.9, 6.55, -0.5), L(838.5, 8.3, 3.2))
shell.parts = [cut.part(q, *PORCH, **p.in_building(shell)) for q in shell.parts]
shell.collision = cut.collision(shell.collision, *PORCH, **p.in_building(shell))


# ---------------------------------------------------------------------------------------------- thirty years of smoke
def stained(name, change):
    """A texture of the room of the game, with its colours changed, under a new name in the archive of this place."""
    im = np.asarray(pictures.crop('gen_offtrackint', name).convert('RGB'), float)
    lum = (im @ (0.3, 0.6, 0.1))[..., None]
    return p.texture('ar_' + name[:14], Image.fromarray(np.clip(change(im, lum), 0, 255).astype(np.uint8)), plain=True)


def nicotine(im, lum):
    """The light blue paint becomes a tan one, the dark blue a dark brown, and the other colours of the mural go dull."""
    out = (0.55 * im + 0.45 * lum) * (0.86, 0.74, 0.58)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    blue = (b > r * 1.25) & (b > g * 1.02)
    light = blue & (b > 190)
    out[light] = (lum[light] / 145) * np.array((166, 134, 94))
    dark = blue & ~light
    out[dark] = (0.35 + lum[dark] / 130) * np.array((66, 46, 34))
    return out


NEW = {name: stained(name, change) for name, change in {
    'otb_mural1': nicotine, 'otb_mural2': nicotine, 'otb_mural3': nicotine, 'otb_mural4': nicotine,
    'bluemat_32': lambda im, lum: (lum / lum.mean()) * (92, 58, 36),  # the counter, now dark brown
    'otb_floor1': lambda im, lum: (0.2 * im + 0.8 * lum) * (0.86, 0.69, 0.52),
    'otb_rooftile1': lambda im, lum: im * (0.95, 0.85, 0.69),
}.items()}
for q in shell.parts:
    for material in q.materials:
        name = (material['texture'] or '').lower()
        if name in NEW:
            material['texture'] = NEW[name]
        elif name:
            p.texture(name, like=(shell.archive, name))
shell.archive = p.archive
p.model(shell)
# The glass of the counter is seen through the street door, so it must be drawn from far away, as our own models are.
p.model(next(t for t in moved if t.name == 'otb_glass'))
# The lamp of the back office stays below the lowered ceiling.
next(t for t in moved if t.name == 'cj_mlight9').position -= (0, 0, 0.17)


# ---------------------------------------------------------------------------------------------- the street door
building = p.building
DOOR = (-16.20, -14.76)  # 3 cm smaller on each side than the door, which is from -16.23 to -14.73 and up to -2.0
TOP, SILL = -2.03, FL - 0.02
INNER = p.room_wall(shell, 0, 16.51, (DOOR_Y - 2.0, -4.0), (DOOR_Y - 0.9, -2.4))
OUTER = 16.88
# The doorway of the room is 4 cm wider on each side than the passage. Three strips of wall close the difference.
paint = next((q.uv[i] for q in shell.parts for i in np.flatnonzero(np.linalg.norm(building.local(shell.world(q.v)) - (INNER, -16.24, FL), axis=1) < 0.05)
              if any(q.materials[q.mat[k]]['texture'] == NEW['otb_mural3'] for k in np.flatnonzero((q.t == i).any(1)))))
for a, b, low, high in ((-16.25, DOOR[0], SILL, -1.98), (DOOR[1], -14.73, SILL, -1.98), (DOOR[0], DOOR[1], TOP, -1.98)):
    p.close_wall(shell, (a, low), (b, high), 0, INNER, -1, (NEW['otb_mural3'], lambda c: np.tile(paint, (4, 1))))
parts = []
for q in building.parts:
    # The dark space behind the old painted door is not needed any more.
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) != 'black256'])
    parts.append(q)
parts.append(cut.frame((INNER, DOOR[0], SILL), (OUTER, DOOR[1], TOP), 0, 'newall10', uv=0.3))
# The collision of the building is solid. Take out the room and the passage.
solid = building.collision
for low, high in (((0.36, -24.45, FL - 0.03), (16.55, -10.92, -0.33)), ((15.8, DOOR[0] - 0.08, FL - 0.03), (17.3, DOOR[1] + 0.08, TOP + 0.1))):
    solid = cut.collision(solid, low, high)
side = cut.frame((INNER, DOOR[0] - 0.11, SILL), (OUTER - 0.05, DOOR[1] + 0.11, TOP + 0.09), 0, 'newall10')
solid.add_faces(side.v, side.t, int(solid.mat[0]))
p.change_building(parts, solid)
p.swap_door('gen_doorext01')  # people look into the shop through a glass door

# ---------------------------------------------------------------------------------------------- what the men left there
FONT = 'C:/Windows/Fonts/'


def results_board():
    """A chalk board with the races of the morning. The horses are made up."""
    im = Image.new('RGB', (1024, 512), (38, 54, 44))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(3)
    noise = rng.normal(0, 4, (512, 1024, 1))
    smear = np.asarray(Image.fromarray((rng.random((16, 32)) * 255).astype(np.uint8)).resize((1024, 512), Image.BICUBIC), float)[..., None]
    im = Image.fromarray(np.clip(np.asarray(im, float) + noise + (smear - 128) * 0.07, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    big, font = ImageFont.truetype(FONT + 'segoeprb.ttf', 58), ImageFont.truetype(FONT + 'segoeprb.ttf', 45)
    chalk, yellow = (222, 224, 214), (232, 212, 130)

    def write(x, y, text, f, fill, right=False):
        width = d.textlength(text, font=f)
        x = x - width if right else x
        assert 40 <= x and x + width <= 984, text
        d.text((x, y), text, font=f, fill=fill)

    write(62, 18, 'RESULTS', big, yellow)
    write(964, 30, 'RED COUNTY DOWNS', font, chalk, right=True)
    d.line((60, 104, 964, 106), fill=chalk, width=4)
    for i, (race, winner, odds) in enumerate((('1st', 'Flint Creek Dandy', '3-1'), ('2nd', 'Widow Maker', '8-1'), ('3rd', 'Dusty Alimony', '5-2'),
                                              ('4th', 'Last Rent Money', '40-1'), ('5th', 'Tin Roof Sally', '7-2'), ('6th', '', ''))):
        y = 120 + 60 * i
        write(66, y, race, font, yellow)
        write(200, y, winner, font, chalk)
        write(960, y, odds, font, chalk, right=True)
    return im


def clock_face():
    im = Image.new('RGB', (256, 256), (70, 50, 34))
    d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 249, 249), fill=(36, 30, 26))
    d.ellipse((18, 18, 237, 237), fill=(222, 212, 186))
    font = ImageFont.truetype(FONT + 'arialbd.ttf', 26)
    for i in range(60):
        a, inner = math.radians(6 * i), 93 if i % 5 == 0 else 101
        d.line((128 + inner * math.sin(a), 128 - inner * math.cos(a), 128 + 106 * math.sin(a), 128 - 106 * math.cos(a)),
               fill=(30, 26, 22), width=4 if i % 5 == 0 else 2)
    for hour in range(1, 13):
        a = math.radians(30 * hour)
        d.text((128 + 76 * math.sin(a), 128 - 76 * math.cos(a)), str(hour), font=font, fill=(30, 26, 22), anchor='mm')
    for hours, length, width in ((2.35, 52, 9), (4.2, 82, 6)):  # twenty-one minutes past two
        a = math.radians(30 * hours)
        d.line((128, 128, 128 + length * math.sin(a), 128 - length * math.cos(a)), fill=(20, 18, 16), width=width)
    d.ellipse((120, 120, 136, 136), fill=(20, 18, 16))
    return im


def wall(axis, at, low, high):
    """Where the wall of the old room is, in the frame of the building."""
    return p.room_wall(shell, axis, at, low, high)


NORTH = wall(1, -10.95, (L(825.5, 0)[0], FL + 1.3), (L(827.5, 0)[0], FL + 2.3))
SOUTH = wall(1, -24.42, (L(822.5, 0)[0], FL + 1.3), (L(825.5, 0)[0], FL + 2.3))
EAST = wall(0, 16.51, (L(0, 9.0)[1], FL + 1.3), (L(0, 11.0)[1], FL + 2.4))
# The chalk board between the office door and the ledge, above the bin.
sets.picture(p, (L(826.55, 0)[0], NORTH, FL), 270, image=results_board(), name='ar_betboard', width=2.9, height=1.45, z=1.95, frame=(150, 105, 62), border=0.06)
# The clock above the ledge of the east wall.
sets.picture(p, (EAST, L(0, 9.9)[1], FL), 180, image=clock_face(), name='ar_betclock', width=0.58, height=0.58, z=2.2, frame=(90, 62, 40), border=0.03)
# Pages of the racing paper, pinned to the south wall: the picture of the game.
page = pictures.crop('gen_offtrackint', 'otb_numbers', (0.515, 0.505, 0.99, 0.735)).convert('RGB')
sheet = pictures.crop('gen_offtrackint', 'otb_numbers', (0.515, 0.745, 0.99, 0.995)).convert('RGB')
for k, (x, image, z) in enumerate(((822.55, page, 1.62), (823.55, sheet, 1.52), (824.55, page, 1.7))):
    sets.picture(p, (L(x, 0)[0], SOUTH, FL), 90, image=image, name='ar_betform%d' % (k % 2), width=0.78, height=0.43, z=z,
                 frame=(120, 96, 64), border=0.008, seed=k)


def tip_sheet(title, horses, ground):
    """A sheet with the tips of the day, typed and marked by hand. Every name is made up."""
    im = Image.new('RGB', (256, 256), ground)
    d = ImageDraw.Draw(im)
    big, font = ImageFont.truetype(FONT + 'arialbd.ttf', 22), ImageFont.truetype(FONT + 'cour.ttf', 17)
    assert d.textlength(title, font=big) <= 230
    d.text((128, 26), title, font=big, fill=(30, 26, 24), anchor='mm')
    d.line((14, 46, 242, 46), fill=(30, 26, 24), width=3)
    for i, name in enumerate(horses):
        line = '%d  %s' % (i + 1, name)
        assert d.textlength(line, font=font) <= 228, name
        d.text((16, 60 + 30 * i), line, font=font, fill=(40, 34, 30))
    d.ellipse((10, 86, 236, 116), outline=(150, 40, 35), width=3)
    return im


TIPS = [tip_sheet('TIPS OF THE DAY', ('Copper Kettle', 'Flint Creek', 'Old Mule Road', 'Sunday Debt', 'Blue Norther', 'Cactus Jenny'), (226, 214, 180)),
        tip_sheet('LATE SCRATCHES', ('Hay Fever', 'Dry Gulch', 'Second Wife', 'Red Silo', 'Night Shift', 'Tumbleweed'), (222, 190, 176))]
for k, (axis, x, y, z) in enumerate(((0, 0, 11.0, 1.62), (0, 0, 0.0, 1.7), (1, 829.6, 0, 1.75), (1, 830.45, 0, 1.68), (1, 832.9, 0, 1.72),
                                     (2, 825.7, 0, 1.6), (2, 826.6, 0, 1.72))):
    at, facing = {0: ((EAST, L(0, y)[1], FL), 180), 1: ((L(x, 0)[0], NORTH, FL), 270), 2: ((L(x, 0)[0], SOUTH, FL), 90)}[axis]
    sets.picture(p, at, facing, image=TIPS[k % 2], name='ar_bettip%d' % (k % 2), width=0.42, height=0.52, z=z, frame=(120, 96, 64), border=0.006,
                 seed=10 + k)


def litter(sheets):
    """Flat papers on the floor, in one model: (texture, x and y of the old room, width, depth, degrees)."""
    origin = np.array(L(828.0, 5.0))
    materials, v, t, uv, mat = [], [], [], [], []
    for texture, x, y, wide, deep, degrees in sheets:
        if texture not in [m['texture'] for m in materials]:
            materials.append(dff.material(texture))
        corners = np.array([(-wide / 2, -deep / 2, 0), (wide / 2, -deep / 2, 0), (wide / 2, deep / 2, 0), (-wide / 2, deep / 2, 0)])
        n = len(v)
        v += list(corners @ sets.turn(degrees) + np.array(L(x, y, 0.008 + 0.001 * (len(v) % 5))) - origin)
        uv += [(0, 1), (1, 1), (1, 0), (0, 0)]
        t += [(n, n + 1, n + 2), (n, n + 2, n + 3)]
        mat += [[m['texture'] for m in materials].index(texture)] * 2
    light = lambda c: np.tile(np.array([c, c, c, 255], np.uint8), (len(v), 1))
    p.make([dff.Part(np.array(v), np.array(t), np.array(mat), materials, np.array(uv, float), np.tile((0.0, 0.0, 1.0), (len(v), 1)), light(160), light(120))],
           tuple(origin), name='ar_betlitter')


p.texture('ar_betnews', like=('cuntcuts', 'newspaper1'))
p.texture('ar_betslip', pictures.crop('gen_offtrackint', 'otb_numbers', (0.515, 0.505, 0.99, 0.735), (64, 32)).convert('RGB'), plain=True)
litter([('ar_betnews', 827.9, -0.1, 0.55, 0.42, 25), ('ar_betnews', 831.9, 10.4, 0.55, 0.42, -70)]
       + [('ar_betslip', x, y, 0.2, 0.1, a) for x, y, a in ((826.2, 0.3, 40), (827.0, -0.2, -15), (827.8, 1.2, 80), (828.9, 0.2, 10), (827.4, -1.1, 130),
                                                            (826.5, 1.4, -55), (830.9, 10.6, 20), (832.6, 10.9, -35), (833.5, 10.4, 65),
                                                            (822.6, 1.3, 15), (822.9, 4.6, -75))])


def stand(number, at, degrees=0, middle=(0.0, 0.0)):
    """Put a model of the game so that the point `middle` of the model is at `at` (old room, height above the floor), turned."""
    name, archive = scene.assets.models()[number][:2]
    rows = sets.turn(degrees) @ p.building.rows
    thing = scene.Thing(name, archive, W(*at) - np.array((*middle, 0.0)) @ rows, rows, number=number)
    p.room.append(thing)
    return thing


# Stacking chairs in a group by the south wall, turned to the screens above the counter. The back of the model is towards +x, so a sitter looks west.
CHAIRS = ((826.7, -0.75, -24), (827.35, 0.45, -13), (828.55, -0.6, -31))
for x, y, degrees in CHAIRS:
    stand(1811, (x, y, 0.63), degrees)
# Stools at the two ledges where people fill in their slips.
for x, y in ((830.55, 11.15), (834.0, 11.05), (834.05, 0.55)):
    stand(1805, (x, y, 0.25))
# Standing ashtrays beside the chairs and the ledges, and saucers full of ends on the ledges.
for at in ((828.45, 0.55), (829.3, 11.35)):
    stand(1549, (*at, 0.0))


def ledge_height(x, y):
    """The top of the ledge at a point of the old room, above the floor."""
    tri = np.vstack([p.building.local(shell.world(q.v))[q.t] for q in shell.parts])
    here = L(x, y)
    a, ab, ac = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    n = np.cross(ab, ac)
    flat = abs(n[:, 2]) > 0.9 * np.linalg.norm(n, axis=1)
    a, ab, ac, n = a[flat], ab[flat], ac[flat], n[flat, 2]
    u = ((here[0] - a[:, 0]) * ac[:, 1] - (here[1] - a[:, 1]) * ac[:, 0]) / n
    v = ((here[1] - a[:, 1]) * ab[:, 0] - (here[0] - a[:, 0]) * ab[:, 1]) / n
    z = (a[:, 2] + u * ab[:, 2] + v * ac[:, 2])[(u >= 0) & (v >= 0) & (u + v <= 1)] - FL
    z = z[(z > 0.6) & (z < 1.5)]
    assert len(z), 'no ledge at %s' % (here,)
    return float(z.max())


for x, y in ((831.4, 11.75), (833.3, 11.75), (834.6, 10.0)):
    stand(1665, (x, y, ledge_height(x, y)))

# ---------------------------------------------------------------------------------------------- the shop, the mission, the people
p.remove_door('GENOTB', 1288.8, 271.0)
p.mission_door('GENOTB', 'CAT4')
# If the mission shall play in this room one day: [Area.BettingMontgomery] with Script=CAT4, Area=3, Offset=0, one Sub1 with the
# rotation and anchor of the zone, and two Point lines for the corners of the satchel box (819.55,8.09 and 822.27,10.98),
# because a turned box has another shape. Untested.
low, high = p.box()
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*(low - (0, 0, 1)), *(high + (0, 0, 1)))
p.ini = '''[Indoor.BettingMontgomery]
Box=%s
Name=GENOTB
Audio=OTB
Sky=1

[Zone.BettingMontgomery]
Interior=GENOTB
Area=3
Box=%s
%s
Virtual=OTBSHP,OTBSTAF,FFPNC
Aware=INTMAN
Preview1=172, 820.3698,-0.3935,1003.180, 270
Preview2=11, 820.1330,4.2015,1003.180, 270
Preview3=172, 820.3185,6.4021,1003.180, 270
Preview4=11, 820.0000,2.0000,1003.000, 270
PreviewRadius=60
''' % (box, box, p.zone_numbers)


def heading(at, direction):
    a = W(*at)
    b = W(at[0] + direction[0], at[1] + direction[1])
    return math.degrees(math.atan2(-(b - a)[0], (b - a)[1])) % 360


# (model, point of the old room, direction of looking, animation, the attractor of the room that the game runs for this person)
PEOPLE = [(95, (825.51, 1.47), (-1, 0.09), 'OTB, WTCHRACE_LOOP', 'OTBWTCH'),  # watches the screens near the counter
          (15, (828.80, 8.99), (-0.57, 0.82), 'OTB, WTCHRACE_CMON', 'OTBWTCH'),  # shouts at a screen
          (44, (832.24, 11.15), (0, 1), 'OTB, BETSLP_LOOP', 'OTBSLP'),  # fills in a slip at the ledge
          (58, (822.15, 2.89), (-1, 0), 'OTB, BETSLP_TNK', 'OTBTILL'),  # at the till
          (161, (826.65, -0.75), (-0.91, 0.41), 'INT_OFFICE, OFF_Sit_Bored_Loop', None),  # on a chair since the morning
          (133, (828.5, -0.6), (-0.86, 0.52), 'INT_OFFICE, OFF_Sit_Read', None)]  # on a chair with the racing paper
crowd = '\n[Crowd.BettingMontgomery]\nCenter=%.2f,%.2f,%.2f\nRadius=40\n' % tuple(W(827.0, 5.0, 0.05))
for i, (model, at, direction, anim, attractor) in enumerate(PEOPLE, 1):
    crowd += 'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\n' % (i, model, *W(*at, 0.05), heading(at, direction))
    if attractor:
        crowd += 'Ped%dType=4\nPed%dAttractor=%s\n' % (i, i, attractor)
    crowd += 'Ped%dAnim=%s\n' % (i, anim)
p.ini += crowd

# ---------------------------------------------------------------------------------------------- what must work
p.street = p.world((19.0, DOOR_Y, -3.8))[0]
p.opening((INNER, DOOR[0], SILL), (OUTER, DOOR[1], TOP), axis=0)
p.goals = {name: W(x, y, 0.9) for name, (x, y) in {
    'inside the street door': (834.0, 7.4), 'at the third till': (822.5, 4.3), 'at the first till': (822.5, -0.3), 'at the far till': (822.5, 6.5),
    'the machine on the south wall': (830.65, 0.2), 'the machine on the east wall': (833.1, 3.25), 'the ledge': (832.2, 10.4),
    'the back office': (822.6, 10.7), 'before the board': (826.5, 10.6), 'the racing pages': (823.5, -0.4)}.items()}
EYES = [W(x, y, 1.65) for x, y in ((833.6, 7.4), (828.0, 5.0), (822.8, 2.0), (831.5, 9.5), (823.0, 10.0), (826.0, 0.5), (834.0, 1.5))]
DOORS = ('gen_doorext01',)

if __name__ == '__main__':
    problems = sets.clashes(p) + p.check(EYES, DOORS)
    print('\n'.join(problems) or 'every check passed')
    print(p.save(), 'zone:', p.zone_numbers.replace('\n', ' '))

    def view(eye, target, things=None, **options):
        return scene.picture(things or p.things(), eye, target, (800, 450), **options)

    at = lambda x, y, z: p.world((x, y, FL + z))[0]
    views = [view(at(27, -22, 2.4), at(16, -16, 1.4)),
             view(W(834.2, 7.4, 1.7), W(824, 4.0, 1.3), fov=85),
             view(W(826.0, 3.0, 1.7), W(835, 6.5, 1.3), fov=85),
             view(W(830.0, 3.6, 1.7), W(826.5, -0.6, 0.8), fov=75),
             view(W(828.0, 2.0, 1.7), W(832, 12, 1.2), fov=85),
             view(W(827.0, 6.0, 1.8), W(820, 2, 1.1), fov=85),
             view(at(8.5, -17.7, 30), at(8.5, -17.69, 0), fov=45, cut=p.building.position[2] + FL + 3.0),
             view(at(8.5, -17.7, 30), at(8.5, -17.69, 0), fov=45, cut=p.building.position[2] + FL + 1.3, collision=True)]
    sheet = Image.new('RGB', (1600, 1800))
    for i, v in enumerate(views):
        sheet.paste(v, (800 * (i % 2), 450 * (i // 2)))
    sheet.save(os.path.join(p.save(), 'views.png'))
    sheet.crop((0, 0, 1600, 900)).save(os.path.join(p.save(), 'progress.png'))
