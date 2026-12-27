"""Chan's herbs and tea (陳記藥材行), a family shop on the west street of Chinatown, San Fierro, in 1992.

The shop is behind one painted front of the block. We replace the painted windows with glass, over a display ledge with
porcelain and jars, and the painted door with one that opens. Inside are the wall of small drawers, the counter with an abacus and
scales, the grandmother's tea table, the family altar and a back room with stock. We change only this front and the space behind it.

Everything is laid out in the frame F of the front: x goes along the front, to the right of someone who looks at it from the street,
y goes into the building, z is the height over the floor.
"""
import calendar
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import pictures
import scene
import txd
from place import Place
import sets

p = Place('HerbShopChinatown', 'chinatown_sfe1', (-2226.5, 665.3), 19080, shared=True)

# x = 0 is the north end of the front, y = 0 the plane of its pilasters, z = 0 the floor, 2 cm over the pavement.
ORIGIN = p.building.local((-2243.08, 694.84, 48.47))
F = np.array(((0.0, -1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)))  # rows: model_point = f @ F + ORIGIN
F_ROWS = F @ p.building.rows


def local(f):
    return np.asarray(f, float) @ F + ORIGIN


def world(f):
    return p.world(local(f))[0]


def heading(dx, dy):
    x, y = (world((dx, dy, 0)) - world((0, 0, 0)))[:2]
    return round(float(np.degrees(np.arctan2(-x, y)))) % 360


LEFT, RIGHT, BACK, CEILING = 0.12, 8.10, 10.2, 3.9
# The painted front, seen from above: pilaster, show window, angled window, door, and the same again.
WINDOW_Y, DOOR_Y = 0.63, 1.54
LEDGE, LEDGE_Y = 1.22, 1.66          # the display ledge behind the windows
SILL, HEAD = 1.22, 3.78              # the glass of the windows, as painted
PARTITION = 6.9                      # the wall to the back room
DOORWAY = (3.39, 4.83)               # the opening of the street door
DOOR_HIGH, TRANSOM = 2.39, 2.47
BACK_DOOR = (6.45, 7.50)

# ---------------------------------------------------------------------------------------------------------------- textures
for name, source in (('ch_floor', ('ab_wooziea', 'ab_tilediamond')), ('ch_wall', ('dr_gsnew', 'washapartwall1_256')),
                     ('ch_panel', ('dr_gsnew', 'mp_gs_woodpanel1')), ('ch_wood', ('contachou1_lae2', 'cj_wood1')),
                     ('ch_red', ('chinese_furn', 'chinese9b')),
                     ('ch_lacquer', ('chinese_furn', 'chinese9')), ('ch_cloth', ('ab_wooziea', 'ab_fabricred')),
                     ('ch_metal', ('contachou1_lae2', 'metalic_64'))):
    p.texture(name, like=source)
sets.glass(p)
p.texture('ch_white', Image.new('RGB', (16, 16), (245, 245, 242)), plain=True)


def font(size, name='simsun'):
    return ImageFont.truetype('C:/Windows/Fonts/%s' % (name + ('.ttc' if name == 'simsun' else '.ttf')), size)


def paper(size, colour, seed, grain=5):
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(colour, float) + noise, 0, 255).astype(np.uint8))


def centred(picture, box, text, size, colour, name='simsun'):
    """Text in the middle of a box, made smaller until it fits with a margin."""
    d = ImageDraw.Draw(picture)
    x0, y0, x1, y1 = box
    while True:
        l, t, r, b = d.textbbox((0, 0), text, font=font(size, name))
        if r - l <= (x1 - x0) * 0.9 and b - t <= (y1 - y0) * 0.9:
            break
        size -= 1
    d.text(((x0 + x1 - r - l) / 2, (y0 + y1 - b - t) / 2), text, font=font(size, name), fill=colour)


def upright(picture, box, text, size, colour):
    """Chinese characters below one another."""
    x0, y0, x1, y1 = box
    h = (y1 - y0) / len(text)
    for i, c in enumerate(text):
        centred(picture, (x0, y0 + i * h, x1, y0 + (i + 1) * h), c, size, colour)


HERBS = ('當歸 人參 黃芪 甘草 枸杞 茯苓 白朮 川芎 熟地 白芍 肉桂 桂枝 紅棗 陳皮 半夏 黃連 黃芩 黃柏 連翹 菊花 薄荷 柴胡 葛根 麥冬 天冬 玉竹 '
         '百合 蓮子 山藥 芡實 薏米 杏仁 桃仁 紅花 丹參 三七 牛膝 杜仲 續斷 防風 羌活 獨活 荊芥 紫蘇 藿香 厚朴 蒼朮 砂仁 丁香 茴香 山楂 麥芽 '
         '桑葉 遠志 知母 石膏 澤瀉 玄參 木通 細辛').split()

# The fronts of the drawers: 16 by 8, each with a paper label that names what is in it.
DRAWERS = (16, 8)
front = txd.image('dr_gsnew', 'mp_gs_woodpanel1')
wood = Image.fromarray(np.asarray(front)[..., :3]).resize((64, 64), Image.LANCZOS)
sheet = Image.new('RGB', (1024, 512))
rng = np.random.default_rng(7)
for row in range(DRAWERS[1]):
    for i in range(DRAWERS[0]):
        cell = Image.fromarray(np.clip(np.asarray(wood, float) * rng.uniform(0.72, 0.95), 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(cell)
        d.rectangle((0, 0, 63, 63), outline=(30, 16, 8), width=2)
        d.line((2, 2, 61, 2), fill=(150, 100, 55))
        d.rectangle((17, 4, 46, 44), fill=(204, 176, 124), outline=(120, 90, 50))
        d.ellipse((25, 49, 38, 60), outline=(206, 164, 70), width=3)
        d.ellipse((29, 46, 34, 51), fill=(236, 200, 100))
        upright(cell, (17, 5, 46, 43), HERBS[(row * 16 + i) % len(HERBS)], 20, (26, 18, 12))
        sheet.paste(cell, (64 * i, 64 * row))
p.texture('ch_drawers', sheet)

# Labels of jars and tins, in one texture: 4 by 4 cells.
LABELS = ['枸杞', '紅棗', '陳皮', '蓮子', '菊花', '人參', '百合', '杏仁', '龍井', '普洱', '鐵觀音', '壽眉', '香片', '烏龍', '甘草', '山楂']
labels = Image.new('RGB', (256, 256))
for i, text in enumerate(LABELS):
    tin = 8 <= i < 14
    cell = paper((64, 64), (158, 34, 26) if tin else (226, 214, 180), 20 + i, 4)
    ImageDraw.Draw(cell).rectangle((4, 4, 59, 59), outline=(216, 176, 80) if tin else (150, 40, 30), width=2)
    centred(cell, (6, 6, 58, 58), text, 34, (240, 208, 120) if tin else (30, 24, 20))
    labels.paste(cell, (64 * (i % 4), 64 * (i // 4)))
p.texture('ch_labels', labels)


def label_uv(name):
    i = LABELS.index(name)
    return (i % 4 / 4, i // 4 / 4, i % 4 / 4 + 0.25, i // 4 / 4 + 0.25)


# Dried goods: loose pieces seen from close by, six kinds in one texture.
KINDS = {'jujube': (132, 40, 24), 'mushroom': (108, 82, 58), 'root': (196, 168, 120), 'leaf': (108, 112, 62), 'goji': (188, 74, 28),
         'seed': (222, 208, 170)}
goods = Image.new('RGB', (384, 256), (60, 46, 34))
for k, (name, colour) in enumerate(KINDS.items()):
    cell = paper((128, 128), tuple(int(c * 0.55) for c in colour), 40 + k, 8)
    d = ImageDraw.Draw(cell)
    for _ in range(420):
        x, y, a, b = rng.uniform(0, 128), rng.uniform(0, 128), rng.uniform(4, 9), rng.uniform(3, 7)
        tint = rng.uniform(0.7, 1.2)
        d.ellipse((x - a, y - b, x + a, y + b), fill=tuple(int(min(255, c * tint)) for c in colour), outline=tuple(int(c * 0.45) for c in colour))
    goods.paste(cell, (128 * (k % 3), 128 * (k // 3)))
goods = goods.resize((256, 256), Image.LANCZOS)
p.texture('ch_goods', goods)


def goods_uv(name):
    k = list(KINDS).index(name)
    return (k % 3 / 3 + 0.02, k // 3 / 2 + 0.02, k % 3 / 3 + 0.31, k // 3 / 2 + 0.48)


# Blue on white, as on old porcelain: two borders and a winding tendril with leaves.
china = paper((128, 128), (232, 236, 240), 50, 3)
d = ImageDraw.Draw(china)
BLUE = (42, 66, 138)
for y in (4, 26, 100, 122):
    d.line((0, y, 128, y), fill=BLUE, width=3)
for x in range(0, 129, 16):
    d.arc((x - 7, 8, x + 7, 22), 180, 360, fill=BLUE, width=3)
    d.ellipse((x + 5, 108, x + 11, 116), fill=BLUE)
points = [(x, 63 + 20 * np.sin(x / 128 * 4 * np.pi)) for x in range(0, 129, 2)]
d.line(points, fill=BLUE, width=4)
for x, y in points[4::8]:
    side = -1 if y > 63 else 1
    d.ellipse((x - 7, y + side * 14 - 6, x + 7, y + side * 14 + 6), fill=BLUE)
    d.arc((x - 12, y + side * 8 - 10, x + 8, y + side * 8 + 10), 0, 200, fill=BLUE, width=2)
p.texture('ch_porcelain', china, plain=True)

# Signs and papers, in one texture of 1024 x 1024.
PAPERS = {}


def sheet_of(name, picture, size=None):
    PAPERS[name] = picture.resize(size, Image.LANCZOS) if size else picture


board = paper((1024, 192), (30, 18, 14), 60, 4)
ImageDraw.Draw(board).rectangle((8, 8, 1015, 183), outline=(196, 150, 60), width=8)
centred(board, (20, 10, 1004, 182), '陳 記 藥 材 行', 150, (232, 190, 84))
sheet_of('board', board, (1024, 176))

month = paper((256, 384), (236, 230, 212), 61, 3)
d = ImageDraw.Draw(month)
d.rectangle((0, 0, 255, 120), fill=(166, 36, 28))
centred(month, (0, 4, 256, 72), '壬申年', 56, (244, 214, 130))
centred(month, (0, 72, 256, 118), '1992', 40, (244, 214, 130), 'georgiab')
centred(month, (0, 126, 256, 164), 'AUGUST', 28, (40, 30, 26), 'georgia')
for row, week in enumerate([['S', 'M', 'T', 'W', 'T', 'F', 'S']] + calendar.Calendar(6).monthdayscalendar(1992, 8)):
    for i, day in enumerate(week):
        if day:
            centred(month, (8 + 34 * i, 168 + 33 * row, 42 + 34 * i, 201 + 33 * row), str(day), 19, (166, 36, 28) if i == 0 else (40, 30, 26), 'georgia')
sheet_of('calendar', month, (200, 300))

tablet = paper((128, 384), (130, 24, 18), 62, 3)
ImageDraw.Draw(tablet).rectangle((5, 5, 122, 378), outline=(214, 170, 70), width=5)
upright(tablet, (14, 16, 114, 368), '陳氏歷代祖先', 62, (240, 204, 100))
sheet_of('tablet', tablet, (100, 300))

luck = paper((384, 96), (186, 38, 28), 63, 4)
centred(luck, (0, 0, 384, 96), '出入平安', 84, (30, 18, 14))
sheet_of('luck', luck)

door_sign = paper((512, 128), (30, 18, 14), 64, 3)
centred(door_sign, (0, 0, 512, 78), '陳記藥材', 70, (232, 190, 84))
centred(door_sign, (0, 78, 512, 124), "CHAN'S HERBS AND TEA", 34, (232, 190, 84), 'georgiab')
sheet_of('door', door_sign)

notice = paper((256, 320), (238, 234, 222), 65, 3)
centred(notice, (0, 10, 256, 66), 'OPEN', 46, (30, 24, 20), 'georgiab')
for i, line in enumerate(('Monday to Saturday', '9 to 6', 'Sunday', '10 to 3', 'Prescriptions filled')):
    centred(notice, (0, 80 + 44 * i, 256, 120 + 44 * i), line, 23, (30, 24, 20), 'georgia')
sheet_of('hours', notice, (200, 250))

# A handwritten note beside the tea table. It is the only joke in the shop.
note = paper((256, 256), (242, 226, 132), 66, 4)
for i, line in enumerate(('No, we do not', 'sell Sprunk.', 'Sit down.', 'Drink your tea.')):
    centred(note, (0, 40 + 46 * i, 256, 86 + 46 * i), line, 30, (32, 40, 96), 'segoepr')
ImageDraw.Draw(note).rectangle((94, 0, 162, 24), fill=(206, 196, 160))
sheet_of('note', note, (192, 192))

plaque = paper((512, 160), (132, 24, 18), 67, 3)
ImageDraw.Draw(plaque).rectangle((8, 8, 503, 151), outline=(214, 170, 70), width=6)
centred(plaque, (16, 8, 496, 152), '妙 手 回 春', 100, (240, 204, 100))
sheet_of('plaque', plaque)
scroll = paper((96, 384), (186, 38, 28), 68, 4)
upright(scroll, (6, 8, 90, 376), '童叟無欺', 76, (30, 18, 14))
sheet_of('scroll', scroll, (75, 300))
scroll = paper((96, 384), (186, 38, 28), 69, 4)
upright(scroll, (6, 8, 90, 376), '貨真價實', 76, (30, 18, 14))
sheet_of('scroll2', scroll, (75, 300))
clock = Image.new('RGB', (160, 160), (70, 40, 24))
d = ImageDraw.Draw(clock)
d.ellipse((8, 8, 151, 151), fill=(236, 230, 212), outline=(196, 150, 60), width=6)
for hour in range(1, 13):
    a = np.radians(hour * 30)
    x, y = 80 + 55 * np.sin(a), 80 - 55 * np.cos(a)
    centred(clock, (x - 11, y - 11, x + 11, y + 11), str(hour), 18, (30, 24, 20), 'georgia')
d.line((80, 80, 52, 64), fill=(20, 16, 14), width=6)
d.line((80, 80, 112, 56), fill=(20, 16, 14), width=4)
sheet_of('clock', clock)

PHOTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'gate.png')
if not os.path.exists(PHOTO):
    os.makedirs(os.path.dirname(PHOTO), exist_ok=True)
    pictures.photo((-2262, 748, 53), (-2240, 726, 54), (384, 288), radius=200, old=True, lod=True).save(PHOTO)
mount = Image.new('RGB', (416, 320), (226, 216, 190))
mount.paste(Image.open(PHOTO).convert('RGB'), (16, 16))
sheet_of('photo', mount, (312, 240))
PHOTO2 = os.path.join(os.path.dirname(PHOTO), 'bridge.png')
if not os.path.exists(PHOTO2):
    pictures.photo((-2585, 1280, 42), (-2690, 1560, 50), (384, 288), radius=450, old=True, lod=True).save(PHOTO2)
mount = Image.new('RGB', (320, 240), (226, 216, 190))
mount.paste(Image.open(PHOTO2).convert('RGB').resize((296, 216), Image.LANCZOS), (12, 12))
sheet_of('photo2', mount, (240, 180))
# We put the papers into the texture in rows, the tallest first.
papers, BOXES = Image.new('RGB', (1024, 1024), (40, 20, 14)), {}
x = y = row = 0
for name, picture in sorted(PAPERS.items(), key=lambda q: -q[1].height):
    if x + picture.width > 1024:
        x, y, row = 0, y + row + 4, 0
    assert y + picture.height <= 1024, 'the papers do not fit into their texture'
    papers.paste(picture, (x, y))
    BOXES[name] = (x / 1024, y / 1024, (x + picture.width) / 1024, (y + picture.height) / 1024)
    x, row = x + picture.width + 4, max(row, picture.height)
p.texture('ch_papers', papers)

# ---------------------------------------------------------------------------------------------------------------- meshes
LAMPS = [(1.3, 3.3), (1.3, 5.0), (4.4, 3.1), (4.4, 5.6), (6.8, 3.0), (2.6, 8.6), (6.3, 8.6)]
LAMP_Z = 2.95
SURFACE = int(p.original.collision.mat[0]) if len(p.original.collision.mat) else 4


def lamp_light(points):
    """Pools of light under the lamps, on a darker ground."""
    d = np.stack([np.linalg.norm((points - (x, y, LAMP_Z)) * (1, 1, 0.55), axis=1) for x, y in LAMPS], 1)
    return np.clip(0.70 + 0.30 * np.exp(-(d / 1.9) ** 2).sum(1), 0.7, 1.12)


class Mesh:
    """Flat faces in F. We put the colours in the vertices, not in the materials, so that each texture needs only one draw call."""

    def __init__(self, name):
        self.name, self.faces, self.boxes, self.tris = name, [], [], []

    def stop(self, low, high):
        self.boxes.append((tuple(map(float, low)), tuple(map(float, high))))

    def stop_face(self, points):
        for tri in ((0, 1, 2), (0, 2, 3)):
            q = [points[i] for i in tri]
            self.tris += [q, q[::-1]]

    def quad(self, points, uv, texture, colour=(255, 255, 255), light=1.0, solid=False, glow=False):
        """Add a flat face. Give the points counter-clockwise as seen from the front."""
        points = np.array(points, float)
        light = np.broadcast_to(light, 4).astype(float)
        if not glow:
            light = light * lamp_light(points)
        self.faces.append((points, np.array(uv, float), texture, colour, light, glow))
        if solid:
            self.stop_face(points)

    def wall(self, corner, along, up, texture, uv=None, **kw):
        """A rectangle from `corner`, spanned by `along` and `up`. Its front is along x up. uv: (left, top, right, bottom)."""
        c, a, b = np.array(corner, float), np.array(along, float), np.array(up, float)
        if uv is None:
            uv = (0, 0, np.linalg.norm(a), np.linalg.norm(b))
        u0, v0, u1, v1 = uv
        self.quad([c, c + a, c + a + b, c + b], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], texture, **kw)

    def box(self, low, high, texture, scale=1.0, skip='', uv=None, solid=False, **kw):
        """A box from `low` to `high`. skip: faces to leave out, of 'xXyYzZ'."""
        low, high = np.array(low, float), np.array(high, float)
        centre, h = (low + high) / 2, (high - low) / 2
        if solid:
            self.stop(low, high)
        for axis in range(3):
            for sign in (1, -1):
                if 'xXyYzZ'[2 * axis + (sign > 0)] in skip:
                    continue
                n = np.zeros(3)
                n[axis] = sign
                up = np.array((0, 0, 1.0)) if axis < 2 else np.array((0, 1.0, 0))
                right = np.cross(up, n)
                w, t = abs(right) @ h, abs(up) @ h
                c = centre + n * h - right * w - up * t
                shade = kw.get('light', 1.0) * (1.0, 0.92, 0.86)[0 if axis == 2 else 1 if axis == 1 else 2]
                self.wall(c, 2 * w * right, 2 * t * up, texture, uv=uv or (0, 0, 2 * w * scale, 2 * t * scale), **dict(kw, light=shade))

    def round(self, x, y, z0, z1, r, texture, sides=8, top=None, colour=(255, 255, 255), uv=None, r1=None, lid=None, glow=False, light=1.0):
        """An upright round thing, r wide at z0 and r1 at z1. lid: (texture, colour, uv) of its top, which rises by `top` in the middle."""
        r1 = r if r1 is None else r1
        ring = [np.array((np.cos(a), np.sin(a), 0)) for a in np.linspace(0, 2 * np.pi, sides + 1)]
        c = np.array((x, y, 0.0))
        for i in range(sides):
            a, b = ring[i], ring[i + 1]
            points = [c + a * r + (0, 0, z0), c + b * r + (0, 0, z0), c + b * r1 + (0, 0, z1), c + a * r1 + (0, 0, z1)]
            u0, v0, u1, v1 = uv or (0, 0, 1, 1)
            s0, s1 = u0 + (u1 - u0) * i / sides, u0 + (u1 - u0) * (i + 1) / sides
            shade = light if glow else light * (0.8 + 0.28 * abs(np.cos(2 * np.pi * (i + 0.5) / sides + 0.6)))
            self.quad(points, [(s0, v1), (s1, v1), (s1, v0), (s0, v0)], texture, colour=colour, light=shade, glow=glow)
        if lid is not None:
            tex, tint, q = lid
            u0, v0, u1, v1 = q
            at = lambda d: ((u0 + u1) / 2 + d[0] * (u1 - u0) / 2, (v0 + v1) / 2 - d[1] * (v1 - v0) / 2)
            middle = c + (0, 0, z1 + (top or 0))
            for i in range(sides):
                a, b = ring[i], ring[i + 1]
                self.quad([middle, c + a * r1 + (0, 0, z1), c + b * r1 + (0, 0, z1), middle],
                          [((u0 + u1) / 2, (v0 + v1) / 2), at(a), at(b), ((u0 + u1) / 2, (v0 + v1) / 2)], tex, colour=tint, glow=glow, light=light)

    def rod(self, start, end, radius, texture='ch_white', sides=4, colour=(255, 255, 255), light=1.0, end_cap=False):
        start, end = np.array(start, float), np.array(end, float)
        axis = (end - start) / np.linalg.norm(end - start)
        x = np.cross(axis, (0, 0, 1.0) if abs(axis[2]) < 0.9 else (1.0, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        ring = [x * np.cos(a) + y * np.sin(a) for a in np.linspace(0, 2 * np.pi, sides + 1)]
        for i in range(sides):
            a, b = ring[i] * radius, ring[i + 1] * radius
            self.quad([start + a, start + b, end + b, end + a], [(0, 1), (1, 1), (1, 0), (0, 0)], texture, colour=colour, light=light)
            if end_cap:
                self.quad([end, end + a, end + b, end], [(0, 1), (1, 1), (1, 0), (0, 0)], texture, colour=colour, light=light)

    def make(self, glass=False, day=160, night=138):
        v, t, mat, uv, normal, shade_day, shade_night, materials, keys = [], [], [], [], [], [], [], [], {}
        warm = np.array((1.0, 0.91, 0.77))
        for points, q_uv, texture, colour, light, glow in self.faces:
            if texture not in keys:
                keys[texture] = len(materials)
                materials.append(dff.material(texture))
            base = len(v)
            v += list(points)
            uv += list(q_uv)
            n = np.cross(points[1] - points[0], points[2] - points[0]) + np.cross(points[2] - points[0], points[3] - points[0])
            normal += [n / (np.linalg.norm(n) + 1e-12)] * 4
            tint = np.array(colour, float) / 255
            for k in light:
                shade_day.append([int(min(255, day * k * w * c * (1.5 if glow else 1))) for w, c in zip(warm, tint)] + [255])
                shade_night.append([int(min(255, night * k * w * c * (1.6 if glow else 1))) for w, c in zip(warm, tint)] + [255])
            for tri in ((0, 1, 2), (0, 2, 3)):
                a, b, c = points[list(tri)]
                if np.linalg.norm(np.cross(b - a, c - a)) < 1e-6:
                    continue
                t.append([base + i for i in tri])
                mat.append(keys[texture])
        part = dff.Part(v, t, mat, materials, uv, np.array(normal), np.array(shade_day, np.uint8), np.array(shade_night, np.uint8), self.name)
        collision = None
        if self.tris or self.boxes:
            collision = col.Collision('new', 0)
            collision.boxes = [(*low, *high, SURFACE, 0, 0, 0) for low, high in self.boxes]
            if self.tris:
                tri = np.array(self.tris, float).reshape(-1, 3)
                collision.add_faces(tri, np.arange(len(tri)).reshape(-1, 3), SURFACE)
        return p.make([part], ORIGIN, collision, rows=F_ROWS)


def pieces(a, b, step=1.3):
    n = max(1, int(np.ceil((b - a) / step - 1e-6)))
    return list(np.linspace(a, b, n + 1))


# ---------------------------------------------------------------------------------------------------------------- the shell
shell = Mesh('shell')
JADE, CREAM = (176, 206, 172), (236, 224, 190)
DADO = 1.05


def wall(corner, end, z0=0.0, z1=CEILING, colour=JADE, dado=True, mesh=shell, solid=True):
    """A wall from `corner` to `end` (x, y): dark wood below, paint above. Its front is to the right of the way from corner to end."""
    a, b = np.array((*corner, 0.0)), np.array((*end, 0.0))
    length = np.linalg.norm(b - a)
    cuts = pieces(0, length)
    for s0, s1 in zip(cuts, cuts[1:]):
        start, along = a + (b - a) * s0 / length, (b - a) * (s1 - s0) / length
        levels = [z0, z1]
        if dado and z0 < DADO < z1:
            levels = [z0, DADO, z1]
        for low, high in zip(levels, levels[1:]):
            lower = dado and high <= DADO
            mesh.wall(start + (0, 0, low), along, (0, 0, high - low), 'ch_panel' if lower else 'ch_wall',
                      uv=(s0 / 1.0, 1 - high / DADO, s1 / 1.0, 1 - low / DADO) if lower else (s0 / 2.5, -high / 2.5, s1 / 2.5, -low / 2.5),
                      colour=(215, 190, 175) if lower else colour, light=(0.9, 0.9, 1.0, 1.0) if low == z0 else (1.0, 1.0, 0.88, 0.88),
                      solid=solid)
        if dado and z0 < DADO < z1:
            n = np.cross(along, (0, 0, 1.0))
            n /= np.linalg.norm(n)
            mesh.wall(start + n * 0.012 + (0, 0, DADO - 0.02), along, (0, 0, 0.06), 'ch_wood', colour=(150, 110, 80))


# Floor and ceiling in squares, darker along the walls. The floor of the shop begins behind the display ledges.
for y0, y1 in zip(pieces(DOOR_Y, BACK), pieces(DOOR_Y, BACK)[1:]):
    for x0, x1 in zip(pieces(LEFT, RIGHT), pieces(LEFT, RIGHT)[1:]):
        near = lambda x, y: 0.82 if x in (LEFT, RIGHT) or y == BACK else 1.0
        corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        shell.quad([(x, y, 0) for x, y in corners], [(x / 1.2, y / 1.2) for x, y in corners], 'ch_floor', colour=(208, 196, 176),
                   light=[near(x, y) for x, y in corners], solid=True)
for y0, y1 in zip(pieces(0.66, BACK), pieces(0.66, BACK)[1:]):
    for x0, x1 in zip(pieces(LEFT, RIGHT), pieces(LEFT, RIGHT)[1:]):
        corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)][::-1]
        shell.quad([(x, y, CEILING) for x, y in corners], [(x / 2.6, y / 2.6) for x, y in corners], 'ch_wall', colour=(238, 228, 200),
                   solid=True)
# The ceiling also runs over the recess before the door. From the street that part must look like the dark underside of the
# painted front.
for quad in ([(2.66, 0.66), (5.56, 0.66), (4.92, 1.31), (3.30, 1.31)], [(3.30, 1.31), (4.92, 1.31), (4.92, 1.54), (3.30, 1.54)]):
    shell.quad([(x, y, CEILING - 0.012) for x, y in quad[::-1]], [(0, 0), (1, 0), (1, 1), (0, 1)], 'ch_white', colour=(52, 36, 28))
for y in (2.2, 4.1, 6.0, 8.6):
    shell.box((LEFT, y - 0.07, CEILING - 0.13), (RIGHT, y + 0.07, CEILING), 'ch_wood', colour=(126, 86, 60), skip='Zxx')
# Side walls and back wall.
wall((LEFT, 0.66), (LEFT, DOOR_Y), dado=False)
wall((LEFT, DOOR_Y), (LEFT, PARTITION))
wall((LEFT, PARTITION), (LEFT, BACK), colour=CREAM, dado=False)
wall((LEFT, BACK), (RIGHT, BACK), colour=CREAM, dado=False)
wall((RIGHT, BACK), (RIGHT, PARTITION), colour=CREAM, dado=False)
wall((RIGHT, PARTITION), (RIGHT, DOOR_Y))
wall((RIGHT, DOOR_Y), (RIGHT, 0.66), dado=False)
# The wall to the back room, with its doorway.
for y, flip, colour, dado in ((PARTITION, False, JADE, True), (PARTITION + 0.12, True, CREAM, False)):
    for x0, x1, z0 in ((LEFT, BACK_DOOR[0], 0.0), (BACK_DOOR[1], RIGHT, 0.0), (BACK_DOOR[0], BACK_DOOR[1], 2.3)):
        ends = ((x0, y), (x1, y))
        wall(*(ends[::-1] if flip else ends), z0=z0, colour=colour, dado=dado)
for x, direction in ((BACK_DOOR[0], 1), (BACK_DOOR[1], -1)):
    corner = (x, PARTITION if direction > 0 else PARTITION + 0.12, 0)
    shell.wall(corner, (0, 0.12 * direction, 0), (0, 0, 2.3), 'ch_wood', colour=(150, 100, 70), solid=True)
    shell.box((x - 0.04, PARTITION - 0.02, 0), (x + 0.04, PARTITION, 2.34), 'ch_wood', colour=(140, 92, 62), skip='z')
shell.box((BACK_DOOR[0] - 0.04, PARTITION - 0.022, 2.3), (BACK_DOOR[1] + 0.04, PARTITION, 2.38), 'ch_wood', colour=(140, 92, 62))
shell.wall((BACK_DOOR[0], PARTITION + 0.12, 2.3), (BACK_DOOR[1] - BACK_DOOR[0], 0, 0), (0, -0.12, 0), 'ch_wood', colour=(130, 90, 60))

# The inner side of the front: the wall over the windows, the back of the pilasters and the frame around the door.
PROFILE = [((LEFT, WINDOW_Y + 0.03), (0.76, WINDOW_Y + 0.03)), ((0.76, WINDOW_Y + 0.03), (2.66, WINDOW_Y + 0.03)),
           ((2.66, WINDOW_Y + 0.03), (3.30, 1.31)), ((3.30, 1.31), (3.30, LEDGE_Y))]
MIRROR = lambda q: (8.22 - q[0], q[1])
PROFILE += [(MIRROR(b), MIRROR(a)) for a, b in PROFILE]


def inner(a, b, z0, z1, texture='ch_wood', colour=(150, 100, 70), solid=True):
    """A face along the front profile, seen from the room. a and b go from left to right as seen from the street."""
    shell.wall((b[0], b[1], z0), (a[0] - b[0], a[1] - b[1], 0), (0, 0, z1 - z0), texture, colour=colour, solid=solid)


for a, b in PROFILE:
    inner(a, b, HEAD, CEILING, 'ch_wall', JADE, solid=False)
for side in (lambda a, b: (a, b), lambda a, b: (MIRROR(b), MIRROR(a))):
    inner(*side((LEFT, WINDOW_Y + 0.03), (0.86, WINDOW_Y + 0.03)), LEDGE, HEAD)     # beside the glass of the show window
# The door frame and the bar under the glass over the door.
for x0, x1 in ((2.55, 2.79), (5.43, 5.67)):
    shell.box((x0, WINDOW_Y + 0.035, LEDGE), (x1, 0.79, HEAD), 'ch_wood', colour=(150, 100, 70), skip='zZ', solid=True)
for x0, x1 in ((3.27, DOORWAY[0]), (DOORWAY[1], 4.95)):
    shell.box((x0, 1.27, LEDGE), (x1, DOOR_Y + 0.008, HEAD), 'ch_wood', colour=(150, 100, 70), skip='zZ', solid=True)
for x0, x1 in ((3.30, DOORWAY[0]), (DOORWAY[1], 4.92)):
    shell.box((x0, DOOR_Y + 0.005, 0), (x1, LEDGE_Y, HEAD), 'ch_wood', colour=(150, 100, 70), skip='z', solid=True)
shell.box((DOORWAY[0], DOOR_Y + 0.005, DOOR_HIGH), (DOORWAY[1], LEDGE_Y - 0.01, TRANSOM), 'ch_wood', colour=(150, 100, 70), skip='xX', solid=True)
shell.box((DOORWAY[0], DOOR_Y + 0.005, HEAD), (DOORWAY[1], LEDGE_Y - 0.01, CEILING), 'ch_wood', colour=(150, 100, 70), skip='xXZ')
# Collision for the pavement in the recess before the door.
for tri in ([(0.7, -0.1, -0.015), (7.52, -0.1, -0.015), (7.52, 1.7, -0.015), (0.7, 1.7, -0.015)],):
    shell.stop_face(np.array(tri))
for side in (lambda q: q, MIRROR):
    for a, b in (((0.76, WINDOW_Y), (2.66, WINDOW_Y)), ((2.66, WINDOW_Y), (3.30, 1.28)), ((3.30, 1.28), (3.30, DOOR_Y))):
        shell.stop_face(np.array([(*side(a), 0), (*side(b), 0), (*side(b), SILL), (*side(a), SILL)]))
# The threshold closes the slot between the door and the pavement.
shell.box((DOORWAY[0] - 0.05, DOOR_Y - 0.01, -0.04), (DOORWAY[1] + 0.05, DOOR_Y + 0.11, 0.012), 'ch_metal', colour=(120, 110, 100), skip='z')
shell.make()

# ---------------------------------------------------------------------------------------------------------------- windows and ledges
glass, joinery = Mesh('glass'), Mesh('joinery')
RED = (170, 120, 110)
GLASS_RUNS = [((0.86, WINDOW_Y + 0.005), (2.55, WINDOW_Y + 0.005)), ((2.79, 0.775), (3.28, 1.265))]
GLASS_RUNS += [(MIRROR(b), MIRROR(a)) for a, b in GLASS_RUNS]
GLASS_RUNS.append(((DOORWAY[0], DOOR_Y + 0.04), (DOORWAY[1], DOOR_Y + 0.04)))
for k, (a, b) in enumerate(GLASS_RUNS):
    z0, z1 = (TRANSOM, HEAD) if k == 4 else (SILL, HEAD)
    a3, b3 = np.array((*a, 0.0)), np.array((*b, 0.0))
    along = (b3 - a3) / np.linalg.norm(b3 - a3)
    out = np.cross(along, (0, 0, 1.0))  # towards the street
    glass.quad([a3 + (0, 0, z0), b3 + (0, 0, z0), b3 + (0, 0, z1), a3 + (0, 0, z1)],
               [(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)], 'a51_glass', colour=(200, 210, 210), solid=True)

    def bar(p0, p1, c0, c1, thick=0.035, depth=0.03):
        """A wooden bar along the glass, from p0 to p1 metres along it and from c0 to c1 in height, on both faces of the pane."""
        q0, q1 = a3 + along * p0, a3 + along * p1
        for front in (1, -1):
            o = out * depth * front
            x0, x1 = (q0, q1) if front > 0 else (q1, q0)
            joinery.quad([x0 + o + (0, 0, c0), x1 + o + (0, 0, c0), x1 + o + (0, 0, c1), x0 + o + (0, 0, c1)], [(0, 1), (1, 1), (1, 0), (0, 0)],
                         'ch_wood', colour=RED)
        for s, sign in ((p0, 1), (p1, -1)):
            q = a3 + along * s
            u, v = q - out * depth * sign, q + out * depth * sign
            joinery.quad([u + (0, 0, c0), v + (0, 0, c0), v + (0, 0, c1), u + (0, 0, c1)], [(0, 1), (1, 1), (1, 0), (0, 0)], 'ch_wood', colour=RED)
        for c, sign in ((c0, -1), (c1, 1)):
            u, v = q0 + out * depth, q1 + out * depth
            w, x = q1 - out * depth, q0 - out * depth
            corners = [u, v, w, x] if sign > 0 else [x, w, v, u]
            joinery.quad([q + (0, 0, c) for q in corners], [(0, 1), (1, 1), (1, 0), (0, 0)], 'ch_wood', colour=RED)

    length = np.linalg.norm(b3 - a3)
    bar(0, 0.055, z0, z1)
    bar(length - 0.055, length, z0, z1)
    bar(0.055, length - 0.055, z0, z0 + 0.06)
    bar(0.055, length - 0.055, z1 - 0.06, z1)
    if k in (0, 2, 4):
        bar(0.055, length - 0.055, z1 - 0.55, z1 - 0.50, depth=0.022)
    if k == 4:
        bar(length / 2 - 0.02, length / 2 + 0.02, z0 + 0.06, z1 - 0.55, depth=0.02)

# Below the windows, on the street: wooden boards over the rest of the game's painted window, which showed the ends of clothes.
STALL = [((0.76, WINDOW_Y), (2.66, WINDOW_Y)), ((2.66, WINDOW_Y), (3.30, 1.28)), ((3.30, 1.28), (3.30, DOOR_Y))]
STALL += [(MIRROR(b), MIRROR(a)) for a, b in STALL]
for a, b in STALL:
    a3, b3 = np.array((*a, 0.0)), np.array((*b, 0.0))
    length = np.linalg.norm(b3 - a3)
    along = (b3 - a3) / length
    out = np.cross(along, (0, 0, 1.0))  # towards the street

    def board_on(p0, p1, c0, c1, proud, texture, colour):
        q0, q1 = a3 + along * p0 + out * proud, a3 + along * p1 + out * proud
        joinery.quad([q0 + (0, 0, c0), q1 + (0, 0, c0), q1 + (0, 0, c1), q0 + (0, 0, c1)], [(p0, c1), (p1, c1), (p1, c0), (p0, c0)],
                     texture, colour=colour)

    board_on(-0.012, length + 0.012, -0.02, SILL, 0.02, 'ch_panel', (150, 105, 85))
    board_on(-0.016, length + 0.016, -0.02, 0.14, 0.028, 'ch_wood', (80, 55, 45))
    board_on(-0.016, length + 0.016, SILL - 0.09, SILL, 0.028, 'ch_wood', RED)
    fields = max(1, round(length / 0.65))
    for k in range(fields + 1):
        at = k * (length - 0.07) / fields
        board_on(at, at + 0.07, 0.14, SILL - 0.09, 0.028, 'ch_wood', RED)

# The ledges behind the windows: a wooden cupboard with a board on top that follows the windows.
for flip in (lambda q: q, MIRROR):
    order = (lambda pts: pts) if flip((0, 0))[0] == 0 else (lambda pts: pts[::-1])
    top = [(LEFT, WINDOW_Y + 0.035), (2.66, WINDOW_Y + 0.035), (3.30, 1.31), (3.30, LEDGE_Y), (LEFT, LEDGE_Y)]
    for quad in ([(LEFT, WINDOW_Y + 0.035), (2.66, WINDOW_Y + 0.035), (2.66, LEDGE_Y), (LEFT, LEDGE_Y)],
                 [(2.66, WINDOW_Y + 0.035), (3.30, 1.31), (3.30, LEDGE_Y), (2.66, LEDGE_Y)]):
        pts = order([(*flip(q), LEDGE) for q in quad])
        joinery.quad(pts, [(q[0], q[1]) for q in pts], 'ch_wood', colour=(196, 150, 110))
    a, b = flip((LEFT, LEDGE_Y)), flip((3.30, LEDGE_Y))
    a, b = (a, b) if a[0] < b[0] else (b, a)
    joinery.wall((b[0], LEDGE_Y, 0), (a[0] - b[0], 0, 0), (0, 0, LEDGE - 0.06), 'ch_drawers', uv=(0, 0, 0.75, 0.625), colour=(225, 220, 215))
    joinery.box((a[0], LEDGE_Y - 0.01, LEDGE - 0.06), (b[0], LEDGE_Y + 0.03, LEDGE + 0.005), 'ch_wood', colour=(150, 100, 70), skip='y')
    joinery.stop((a[0], 1.31, 0), (b[0], LEDGE_Y, LEDGE))
    far = flip((2.66, 0))[0]
    joinery.stop((min(a[0], far), WINDOW_Y + 0.02, 0), (max(a[0], far) if flip((0, 0))[0] == 0 else max(b[0], far), 1.31, LEDGE))

# ---------------------------------------------------------------------------------------------------------------- the things
wood_m, small = Mesh('wood'), Mesh('small')
solid_boxes = []


def solid_thing(what, low, high, mesh=wood_m):
    mesh.stop(low, high)
    solid_boxes.append((what, np.array(low, float), np.array(high, float)))


DARK, MID, LIGHTWOOD = (132, 88, 62), (176, 128, 92), (232, 196, 150)


def jar(x, y, z, name, kind, r=0.085, h=0.22, mesh=small):
    """A glass jar with dried goods, a tin lid and a paper label."""
    uv = goods_uv(kind)
    mesh.round(x, y, z, z + h * 0.74, r, 'ch_goods', 6, uv=uv)
    mesh.round(x, y, z + h * 0.74, z + h * 0.9, r, 'ch_white', 6, r1=r * 0.66, colour=(186, 206, 204))
    mesh.round(x, y, z + h * 0.9, z + h, r * 0.68, 'ch_metal', 6, lid=('ch_metal', (255, 255, 255), (0, 0, 1, 1)))


def jar_label(x, y, z, name, facing, r=0.085, h=0.22, mesh=small):
    n = np.array(facing, float)
    right = np.cross((0, 0, 1.0), n)
    c = np.array((x, y, z + h * 0.18)) + n * (r + 0.004)
    mesh.wall(c - right * r * 0.6, right * r * 1.2, (0, 0, h * 0.42), 'ch_labels', uv=label_uv(name))


def tin(x, y, z, name, facing, r=0.08, h=0.24, mesh=small):
    mesh.round(x, y, z, z + h, r, 'ch_red', 6, uv=(0, 0, 1, 0.5), lid=('ch_metal', (255, 255, 255), (0, 0, 1, 1)))
    jar_label(x, y, z + h * 0.1, name, facing, r, h, mesh)


def disc(x, y, z, r, texture, uv, mesh=small, sides=6, **kw):
    """A round face that is seen from below."""
    u0, v0, u1, v1 = uv
    ring = [(x + r * np.cos(a), y + r * np.sin(a), z) for a in np.linspace(0, -2 * np.pi, sides + 1)]
    for a, b in zip(ring, ring[1:]):
        mesh.quad([(x, y, z), a, b, (x, y, z)], [(u0, v0), (u1, v0), (u1, v1), (u0, v0)], texture, **kw)


def pot(x, y, z, r, h, mesh=small):
    """A porcelain ginger jar, painted in blue, with its lid."""
    for z0, z1, a, b, v0, v1 in ((0, 0.2, 0.66, 1.0, 0.75, 1.0), (0.2, 0.6, 1.0, 1.0, 0.25, 0.75), (0.6, 0.82, 1.0, 0.55, 0.0, 0.25)):
        mesh.round(x, y, z + h * z0, z + h * z1, r * a, 'ch_porcelain', 8, r1=r * b, uv=(0, v0, 2, v1))
    mesh.round(x, y, z + h * 0.82, z + h * 0.95, r * 0.58, 'ch_porcelain', 8, r1=r * 0.42, uv=(0, 0, 1, 0.2),
               lid=('ch_porcelain', (255, 255, 255), (0.3, 0.3, 0.7, 0.7)))


def heap(x, y, z, r, h, kind, mesh=small, sides=8):
    uv = goods_uv(kind)
    mesh.round(x, y, z, z + h * 0.55, r, 'ch_goods', sides, r1=r * 0.6, uv=uv)
    mesh.round(x, y, z + h * 0.55, z + h * 0.56, r * 0.6, 'ch_goods', sides, uv=uv, top=h * 0.44, lid=('ch_goods', (255, 255, 255), uv))


def basket(x, y, z, r, kind, mesh=small):
    mesh.round(x, y, z, z + 0.11, r * 0.82, 'ch_wood', 10, r1=r, colour=LIGHTWOOD)
    mesh.round(x, y, z + 0.11, z + 0.135, r * 1.04, 'ch_wood', 10, colour=MID)
    heap(x, y, z + 0.135, r * 0.93, 0.17, kind, mesh, 10)


# ---- on the window ledges, seen from the street.
for k, x in enumerate((0.55, 1.35, 2.15)):
    basket(x, 0.98, LEDGE, 0.23, ('mushroom', 'jujube', 'root')[k])
    pot(x + 0.4, 1.34, LEDGE, 0.13, (0.34, 0.42, 0.34)[k])
jar(2.86, 1.36, LEDGE, '人參', 'root', 0.11, 0.34)
jar_label(2.86, 1.36, LEDGE, '人參', (0, 1, 0), 0.11, 0.34)
for k, x in enumerate((6.05, 6.55, 7.05, 7.55)):
    name, kind = (('枸杞', 'goji'), ('蓮子', 'seed'), ('紅棗', 'jujube'), ('菊花', 'leaf'))[k]
    jar(x, 0.92, LEDGE, name, kind, 0.12, 0.38)
    jar_label(x, 0.92, LEDGE, name, (0, -1, 0), 0.12, 0.38)
for x, r, h in ((5.45, 0.14, 0.46), (6.3, 0.11, 0.3), (6.85, 0.16, 0.5), (7.75, 0.12, 0.34)):
    pot(x, 1.38, LEDGE, r, h)

# ---- the wall of drawers on the left, with jars on the shelves above it.
CAB0, CAB1, CAB_X, CAB_TOP = 2.2, 5.8, 0.54, 1.98
solid_thing('drawer wall', (LEFT, CAB0, 0), (CAB_X, CAB1, CAB_TOP))
wood_m.wall((CAB_X, CAB0, 0.18), (0, CAB1 - CAB0, 0), (0, 0, CAB_TOP - 0.18), 'ch_drawers', uv=(0, 0, 1, 1), colour=(255, 250, 244), light=1.08)
wood_m.box((LEFT, CAB0, 0), (CAB_X - 0.04, CAB1, 0.18), 'ch_wood', colour=(90, 60, 44), skip='xz')
wood_m.box((LEFT, CAB0 - 0.03, CAB_TOP), (CAB_X + 0.03, CAB1 + 0.03, CAB_TOP + 0.05), 'ch_wood', colour=DARK, skip='x')
for y0 in (CAB0 - 0.03, CAB1):
    wood_m.box((LEFT, y0, 0.18), (CAB_X, y0 + 0.03, CAB_TOP), 'ch_wood', colour=DARK, skip='xzZ')
for z in (2.45, 2.86):
    wood_m.box((LEFT, CAB0, z - 0.03), (LEFT + 0.26, CAB1, z), 'ch_wood', colour=DARK, skip='x')
for i in range(11):
    y = CAB0 + 0.2 + i * 0.32
    name = LABELS[(i * 3) % 8]
    jar(LEFT + 0.14, y, 2.45, name, list(KINDS)[(i * 5) % 6], 0.11, 0.3)
    jar_label(LEFT + 0.14, y, 2.45, name, (1, 0, 0), 0.11, 0.3)
for i in range(12):
    y = CAB0 + 0.18 + i * 0.295
    if i % 4 == 2:
        pot(LEFT + 0.14, y, CAB_TOP + 0.05, 0.11, 0.34)
    else:
        jar(LEFT + 0.2, y, CAB_TOP + 0.05, '甘草', list(KINDS)[(i * 7 + 2) % 6], 0.09, 0.24)
for i in range(9):
    tin(LEFT + 0.14, CAB0 + 0.25 + i * 0.39, 2.86, LABELS[8 + i % 6], (1, 0, 0), 0.11, 0.3)
# The name of the house over it.
wood_m.box((LEFT, 2.5, 3.28), (LEFT + 0.05, 5.5, 3.84), 'ch_wood', colour=DARK, skip='x')
wood_m.wall((LEFT + 0.056, 2.54, 3.3), (0, 2.92, 0), (0, 0, 0.52), 'ch_papers', uv=BOXES['board'], light=1.25)

# ---- the counter, with room behind it for the owner.
C0, C1, CY0, CY1, TOP = 1.46, 2.04, 2.45, 5.7, 1.02
solid_thing('counter', (C0, CY0, 0), (C1, CY1, TOP))
wood_m.box((C0 - 0.03, CY0 - 0.04, TOP - 0.05), (C1 + 0.06, CY1 + 0.04, TOP), 'ch_wood', colour=(214, 160, 112), skip='')
wood_m.box((C0, CY0, 0), (C1, CY1, TOP - 0.05), 'ch_wood', colour=DARK, skip='zZ')
for i in range(4):
    y = CY0 + 0.08 + i * (CY1 - CY0 - 0.08) / 4
    wood_m.wall((C1 + 0.008, y, 0.14), (0, (CY1 - CY0) / 4 - 0.1, 0), (0, 0, 0.72), 'ch_panel', uv=(0, 0.08, 1, 0.92), colour=(230, 200, 180))
wood_m.rod((C1 + 0.1, CY0 - 0.02, 0.14), (C1 + 0.1, CY1 + 0.02, 0.14), 0.018, 'ch_metal', 6)

# The abacus, lying on the counter: a dark frame, a bar, rods and beads.
AY, AX = 3.15, 1.75
for low, high in (((AX - 0.13, AY - 0.3, TOP), (AX - 0.11, AY + 0.3, TOP + 0.035)), ((AX + 0.11, AY - 0.3, TOP), (AX + 0.13, AY + 0.3, TOP + 0.035)),
                  ((AX - 0.11, AY - 0.3, TOP), (AX + 0.11, AY - 0.285, TOP + 0.035)), ((AX - 0.11, AY + 0.285, TOP), (AX + 0.11, AY + 0.3, TOP + 0.035)),
                  ((AX - 0.052, AY - 0.285, TOP + 0.008), (AX - 0.04, AY + 0.285, TOP + 0.032))):
    small.box(low, high, 'ch_wood', colour=(214, 160, 100), skip='z')
for i in range(9):
    y = AY - 0.245 + i * 0.061
    small.rod((AX - 0.11, y, TOP + 0.018), (AX + 0.11, y, TOP + 0.018), 0.003, 'ch_metal', 3)
    low_count = (i * 3) % 5
    for x in [AX - 0.095 + 0.018 * (i % 3 == 1)] + [AX - 0.022 + 0.02 * k + (0.03 if k >= low_count else 0) for k in range(4)]:
        small.box((x - 0.008, y - 0.022, TOP + 0.006), (x + 0.008, y + 0.022, TOP + 0.03), 'ch_wood', colour=(96, 52, 36), skip='z')
# A prescription being weighed: three papers with little heaps.
for i, (y, kind) in enumerate(((3.85, 'root'), (4.22, 'goji'), (4.59, 'leaf'))):
    small.wall((1.55, y - 0.14, TOP + 0.004), (0.3, 0, 0), (0, 0.28, 0), 'ch_white', colour=(238, 228, 200))
    heap(1.7, y, TOP + 0.005, 0.08, 0.05, kind)
# The hand scale of the pharmacist on its stand: a rod with a weight, and a small pan on strings.
small.rod((1.62, 5.05, TOP), (1.62, 5.05, TOP + 0.55), 0.014, 'ch_wood', 6, colour=DARK)
small.box((1.54, 4.97, TOP), (1.70, 5.13, TOP + 0.025), 'ch_wood', colour=DARK, skip='z')
small.rod((1.62, 4.78, TOP + 0.52), (1.62, 5.38, TOP + 0.58), 0.008, 'ch_wood', 4, colour=(235, 215, 170))
small.rod((1.62, 5.32, TOP + 0.575), (1.62, 5.32, TOP + 0.43), 0.002, 'ch_metal', 3)
small.round(1.62, 5.32, TOP + 0.38, TOP + 0.43, 0.022, 'ch_metal', 6, lid=('ch_metal', (255, 255, 255), (0, 0, 1, 1)))
for dx, dy in ((0.07, 0.0), (-0.035, 0.06), (-0.035, -0.06)):
    small.rod((1.62, 4.8, TOP + 0.52), (1.62 + dx, 4.8 + dy, TOP + 0.17), 0.0022, 'ch_white', 3, colour=(150, 130, 100))
small.round(1.62, 4.8, TOP + 0.14, TOP + 0.175, 0.05, 'ch_metal', 10, r1=0.09)
heap(1.62, 4.8, TOP + 0.16, 0.073, 0.035, 'seed')            # out to the side of the pan
for a, b in zip(np.linspace(0, 2 * np.pi, 11), np.linspace(0, 2 * np.pi, 11)[1:]):  # the inner side of the pan
    low, high = ([(1.62 + r * np.cos(t), 4.8 + r * np.sin(t), TOP + z) for t in (b, a)] for r, z in ((0.05, 0.14), (0.09, 0.175)))
    small.quad(low + high[::-1], [(0, 1), (1, 1), (1, 0), (0, 0)], 'ch_metal', light=0.8)
# The ledger, open.
small.wall((1.52, 5.36, TOP + 0.012), (0.4, 0, 0), (0, 0.3, 0), 'ch_white', colour=(232, 224, 198))
small.box((1.715, 5.36, TOP), (1.725, 5.66, TOP + 0.016), 'ch_white', colour=(110, 40, 30), skip='z')

# ---- the middle: a low table with baskets, and sacks at its end.
T0, T1, TY0, TY1 = 3.75, 4.95, 3.55, 5.25
solid_thing('goods table', (T0, TY0, 0), (T1, TY1, 1.0))
wood_m.box((T0, TY0, 0.66), (T1, TY1, 0.72), 'ch_wood', colour=MID)
for x in (T0 + 0.05, T1 - 0.11):
    for y in (TY0 + 0.05, TY1 - 0.11):
        wood_m.box((x, y, 0), (x + 0.06, y + 0.06, 0.66), 'ch_wood', colour=DARK, skip='zZ')
wood_m.box((T0 + 0.05, TY0 + 0.05, 0.2), (T1 - 0.05, TY1 - 0.05, 0.24), 'ch_wood', colour=DARK)
for i, kind in enumerate(('jujube', 'mushroom', 'seed', 'goji', 'leaf', 'root')):
    basket(T0 + 0.3 + 0.6 * (i % 2), TY0 + 0.3 + 0.55 * (i // 2), 0.72, 0.26, kind)
for x, y, kind in ((4.0, 3.9, 'mushroom'), (4.6, 4.5, 'root'), (4.05, 4.95, 'jujube')):
    small.round(x, y, 0.24, 0.55, 0.2, 'ch_white', 8, r1=0.17, colour=(186, 160, 116))
    heap(x, y, 0.53, 0.165, 0.08, kind)


def sack(x, y, kind, r=0.24, h=0.58, mesh=small):
    cloth = (188, 164, 120)
    mesh.round(x, y, 0, h * 0.35, r * 0.85, 'ch_white', 10, r1=r, colour=cloth)
    mesh.round(x, y, h * 0.35, h * 0.9, r, 'ch_white', 10, r1=r * 0.9, colour=cloth)
    mesh.round(x, y, h * 0.9, h, r * 0.98, 'ch_white', 10, r1=r * 1.02, colour=(206, 184, 140))
    heap(x, y, h * 0.998, r * 1.02, 0.1, kind, mesh, 10)
    mesh.stop((x - r * 0.8, y - r * 0.8, 0), (x + r * 0.8, y + r * 0.8, h))


sack(3.98, 5.47, 'seed', 0.2, 0.55)
sack(4.55, 5.47, 'mushroom', 0.2, 0.48)
# Two large glazed crocks by the door.
for x, y in ((0.55, 2.0), (7.65, 2.02)):
    for z0, z1, a, b in ((0, 0.2, 0.19, 0.27), (0.2, 0.5, 0.27, 0.27), (0.5, 0.66, 0.27, 0.18)):
        small.round(x, y, z0, z1, a, 'ch_white', 10, r1=b, colour=(108, 72, 44))
    small.round(x, y, 0.66, 0.72, 0.2, 'ch_wood', 10, colour=LIGHTWOOD, lid=('ch_wood', LIGHTWOOD, (0, 0, 1, 1)))
    small.stop((x - 0.24, y - 0.24, 0), (x + 0.24, y + 0.24, 0.72))

# ---- the tea table of the grandmother, by the right window.
TEA = (6.75, 2.95)
solid_thing('tea table', (TEA[0] - 0.4, TEA[1] - 0.4, 0), (TEA[0] + 0.4, TEA[1] + 0.4, 0.7))
wood_m.round(*TEA, 0.66, 0.71, 0.45, 'ch_wood', 12, colour=(120, 66, 50), lid=('ch_wood', (150, 84, 62), (0, 0, 1, 1)))
wood_m.round(*TEA, 0.04, 0.66, 0.055, 'ch_wood', 8, colour=(96, 56, 42))
wood_m.round(*TEA, 0.0, 0.04, 0.26, 'ch_wood', 12, r1=0.2, colour=(96, 56, 42), lid=('ch_wood', (96, 56, 42), (0, 0, 1, 1)))
pot_c = (236, 238, 232)
small.round(TEA[0] - 0.08, TEA[1], 0.71, 0.75, 0.05, 'ch_white', 10, r1=0.09, colour=pot_c)
small.round(TEA[0] - 0.08, TEA[1], 0.75, 0.81, 0.09, 'ch_white', 10, r1=0.065, colour=pot_c, lid=('ch_white', pot_c, (0, 0, 1, 1)))
small.round(TEA[0] - 0.08, TEA[1], 0.81, 0.835, 0.018, 'ch_white', 6, colour=(60, 86, 150), lid=('ch_white', (60, 86, 150), (0, 0, 1, 1)))
small.rod((TEA[0] - 0.01, TEA[1], 0.755), (TEA[0] + 0.08, TEA[1], 0.83), 0.013, 'ch_white', 6, colour=pot_c)
for dz0, dz1 in ((0.80, 0.82), (0.74, 0.76)):
    small.rod((TEA[0] - 0.16, TEA[1], dz0), (TEA[0] - 0.205, TEA[1], 0.78), 0.008, 'ch_white', 4, colour=pot_c)
for dx, dy in ((0.14, 0.17), (0.1, -0.2), (-0.24, 0.16)):
    small.round(TEA[0] + dx, TEA[1] + dy, 0.71, 0.765, 0.024, 'ch_white', 8, r1=0.034, colour=pot_c,
                lid=('ch_white', (150, 110, 50), (0, 0, 1, 1)))
tin(TEA[0] + 0.24, TEA[1], 0.71, '龍井', (-1, 0, 0), 0.06, 0.15)

# ---- the shelves of tea on the right wall, and a bench for customers.
S0, S1 = 4.35, 6.45
solid_thing('tea shelves', (RIGHT - 0.34, S0, 0), (RIGHT, S1, 0.9))
wood_m.box((RIGHT - 0.34, S0, 0), (RIGHT, S1, 0.9), 'ch_panel', scale=1.1, skip='zX', colour=(225, 195, 175))
wood_m.box((RIGHT - 0.36, S0 - 0.02, 0.9), (RIGHT, S1 + 0.02, 0.94), 'ch_wood', colour=MID, skip='X')
for z in (1.4, 1.84, 2.28, 2.72):
    wood_m.box((RIGHT - 0.26, S0, z - 0.03), (RIGHT, S1, z), 'ch_wood', colour=DARK, skip='X')
for y in (S0, (S0 + S1) / 2, S1 - 0.04):
    wood_m.box((RIGHT - 0.26, y, 0.94), (RIGHT, y + 0.04, 2.72), 'ch_wood', colour=DARK, skip='XzZ')
for level, z in enumerate((0.94, 1.4, 1.84, 2.28, 2.72)):
    for i in range(8):
        y = S0 + 0.17 + i * 0.252
        if abs(y - (S0 + S1) / 2) < 0.08:
            continue
        if level in (1, 2):
            tin(RIGHT - 0.14, y, z, LABELS[8 + (i + level) % 6], (-1, 0, 0), 0.09, 0.27)
        elif level == 0:
            jar(RIGHT - 0.17, y, z, '', list(KINDS)[(i + 3) % 6], 0.11, 0.32)
        elif (i + level) % 3 == 0:
            pot(RIGHT - 0.14, y, z, 0.1, 0.3)
        else:
            small.round(RIGHT - 0.14, y, z, z + 0.14, 0.1, 'ch_wood', 8, colour=(214, 170, 120), lid=('ch_cloth', (255, 255, 255), (0, 0, 1, 1)))
# A low bench.
solid_thing('bench', (RIGHT - 0.36, 3.55, 0), (RIGHT - 0.02, 4.2, 0.45))
wood_m.box((RIGHT - 0.38, 3.55, 0.4), (RIGHT - 0.02, 4.2, 0.45), 'ch_wood', colour=MID)
for y in (3.58, 4.11):
    wood_m.box((RIGHT - 0.34, y, 0), (RIGHT - 0.06, y + 0.06, 0.4), 'ch_wood', colour=DARK, skip='zZ')

# ---- the family altar on the back wall of the shop, facing the street door.
AX0, AX1, AY0 = 3.55, 4.95, PARTITION - 0.45
solid_thing('altar', (AX0, AY0, 0), (AX1, PARTITION, 0.96))
wood_m.box((AX0, AY0, 0.9), (AX1, PARTITION, 0.96), 'ch_red', uv=(0, 0, 1, 1), skip='Y')
wood_m.box((AX0 + 0.08, AY0 + 0.05, 0), (AX1 - 0.08, PARTITION, 0.9), 'ch_red', uv=(0, 0, 1, 1), skip='YzZ')
wood_m.wall((AX0 + 0.08, AY0 + 0.038, 0.05), (AX1 - AX0 - 0.16, 0, 0), (0, 0, 0.8), 'ch_lacquer', uv=(0, 0, 1, 1), light=1.1)
mid = (AX0 + AX1) / 2
# The niche above: two posts, a little roof and the tablet of the ancestors.
for x in (mid - 0.36, mid + 0.30):
    wood_m.box((x, PARTITION - 0.2, 0.96), (x + 0.06, PARTITION, 2.08), 'ch_red', uv=(0, 0, 0.2, 1), skip='YzZ')
wood_m.box((mid - 0.46, PARTITION - 0.26, 2.08), (mid + 0.46, PARTITION, 2.18), 'ch_red', uv=(0, 0, 1, 0.3), skip='Y')
wood_m.box((mid - 0.38, PARTITION - 0.22, 2.18), (mid + 0.38, PARTITION, 2.24), 'ch_white', colour=(206, 164, 66), skip='Y')
wood_m.wall((mid - 0.30, PARTITION - 0.012, 0.96), (0.6, 0, 0), (0, 0, 1.12), 'ch_cloth', colour=(235, 215, 205))
small.box((mid - 0.13, PARTITION - 0.06, 1.08), (mid + 0.13, PARTITION - 0.035, 1.88), 'ch_white', colour=(206, 164, 66), skip='Y')
small.wall((mid - 0.115, PARTITION - 0.064, 1.09), (0.23, 0, 0), (0, 0, 0.77), 'ch_papers', uv=BOXES['tablet'], light=1.2)
small.box((mid - 0.17, PARTITION - 0.1, 0.96), (mid + 0.17, PARTITION - 0.02, 1.08), 'ch_red', uv=(0, 0, 1, 0.3), skip='Yz')
# Incense in a bronze pot, two red lamps, three oranges on a plate and three cups of tea.
small.round(mid, AY0 + 0.16, 0.96, 1.07, 0.07, 'ch_white', 10, r1=0.095, colour=(150, 112, 52), lid=('ch_white', (150, 140, 128), (0, 0, 1, 1)))
for i, dx in enumerate((-0.03, 0.0, 0.035)):
    small.rod((mid + dx * 0.5, AY0 + 0.16, 1.06), (mid + dx, AY0 + 0.16, 1.32 - i * 0.015), 0.0035, 'ch_white', 3, colour=(150, 70, 46))
for x in (mid - 0.54, mid + 0.54):
    small.round(x, AY0 + 0.22, 0.96, 0.99, 0.06, 'ch_white', 8, colour=(170, 130, 60))
    small.round(x, AY0 + 0.22, 0.99, 1.14, 0.014, 'ch_white', 6, colour=(150, 40, 30))
    small.round(x, AY0 + 0.22, 1.14, 1.22, 0.03, 'ch_white', 8, r1=0.012, colour=(255, 96, 60), glow=True,
                lid=('ch_white', (255, 130, 80), (0, 0, 1, 1)))
small.round(mid - 0.3, AY0 + 0.17, 0.96, 0.975, 0.1, 'ch_white', 10, r1=0.13, colour=(230, 232, 236), lid=('ch_white', (230, 232, 236), (0, 0, 1, 1)))
for x, y, z in ((mid - 0.345, AY0 + 0.15, 0.975), (mid - 0.255, AY0 + 0.15, 0.975), (mid - 0.30, AY0 + 0.21, 0.975)):
    for z0, z1, a, b in ((0, 0.02, 0.025, 0.045), (0.02, 0.06, 0.045, 0.045), (0.06, 0.08, 0.045, 0.02)):
        stalk = ('ch_white', (240, 140, 30), (0, 0, 1, 1)) if z1 == 0.08 else None  # the top of the orange
        small.round(x, y, z + z0, z + z1, a, 'ch_white', 8, r1=b, colour=(240, 140, 30), lid=stalk)
for i in range(3):
    small.round(mid + 0.2 + 0.09 * i, AY0 + 0.1, 0.96, 1.01, 0.022, 'ch_white', 8, r1=0.033, colour=pot_c, lid=('ch_white', (150, 110, 50), (0, 0, 1, 1)))

# ---- papers on the walls.


def hanging(x, y, z, facing, wide, high, name, mesh=small, light=1.1, frame=False):
    """A paper on a wall. (x, y) is on the wall, z the middle. facing: 'x', '-x', 'y' or '-y'."""
    n = np.array({'x': (1, 0, 0), '-x': (-1, 0, 0), 'y': (0, 1, 0), '-y': (0, -1, 0)}[facing], float)
    right = np.cross((0, 0, 1.0), n)
    c = np.array((x, y, z), float) + n * 0.024
    mesh.wall(c - right * wide / 2 - (0, 0, high / 2), right * wide, (0, 0, high), 'ch_papers', uv=BOXES[name], light=light)
    if frame:
        for side in (-1, 1):
            for half, where in ((np.abs(right) * 0.015 + (0, 0, high / 2 + 0.03), side * right * (wide / 2 + 0.015)),
                                (np.abs(right) * wide / 2 + (0, 0, 0.015), np.array((0, 0, side * (high / 2 + 0.015))))):
                half = half + np.abs(n) * 0.012
                at = c - n * 0.012 + where
                mesh.box(at - half, at + half, 'ch_wood', colour=DARK)


hanging(2.95, PARTITION, 1.75, '-y', 0.46, 0.69, 'calendar')
hanging((BACK_DOOR[0] + BACK_DOOR[1]) / 2, PARTITION, 2.55, '-y', 1.0, 0.25, 'luck')
hanging(5.65, PARTITION, 1.75, '-y', 0.78, 0.6, 'photo', frame=True)
hanging(RIGHT, 2.95, 1.72, '-x', 0.36, 0.36, 'note')
hanging(1.75, PARTITION, 2.72, '-y', 1.6, 0.5, 'plaque', frame=True)
hanging(1.0, PARTITION, 1.7, '-y', 0.28, 1.12, 'scroll')
hanging(2.3, PARTITION, 1.75, '-y', 0.28, 1.12, 'scroll2')
hanging(5.75, PARTITION, 2.65, '-y', 0.42, 0.42, 'clock')
hanging(RIGHT, 2.1, 2.15, '-x', 0.8, 0.62, 'photo2', frame=True)
hanging(LEFT, 6.45, 1.62, 'x', 0.4, 0.5, 'hours', frame=True)
# The name on the glass of the door transom, to be read from the street.
small.wall((DOORWAY[0] + 0.1, DOOR_Y + 0.012, 2.6), (1.24, 0, 0), (0, 0, 0.31), 'ch_papers', uv=BOXES['door'], light=1.3)
small.wall((DOORWAY[1] - 0.1, DOOR_Y + 0.016, 2.6), (-1.24, 0, 0), (0, 0, 0.31), 'ch_wood', colour=DARK)

# ---- the back room: shelves of stock, drying trays, the pot with the medicine, and a desk.
for x0, x1 in ((0.3, 2.9), (3.1, 5.7)):
    solid_thing('stock shelf', (x0, BACK - 0.5, 0), (x1, BACK, 2.3))
    for z in (0.12, 0.82, 1.52, 2.22):
        wood_m.box((x0, BACK - 0.5, z - 0.04), (x1, BACK, z), 'ch_wood', colour=MID, skip='Y')
    for x in (x0, (x0 + x1) / 2 - 0.03, x1 - 0.06):
        wood_m.box((x, BACK - 0.5, 0), (x + 0.06, BACK - 0.44, 2.3), 'ch_wood', colour=DARK, skip='z')
for level, z in enumerate((0.12, 0.82, 1.52, 2.22)):
    for i in range(9):
        x = 0.58 + i * 0.6
        if 2.75 < x < 3.25:
            continue
        what = (i * 2 + level) % 4
        if what == 0:
            small.round(x, BACK - 0.24, z, z + 0.34, 0.2, 'ch_white', 8, r1=0.17, colour=(186, 162, 118))
            heap(x, BACK - 0.24, z + 0.32, 0.16, 0.09, list(KINDS)[(i + level) % 6])
        elif what in (1, 2):
            w, h = (0.24, 0.3) if what == 1 else (0.2, 0.42)
            small.box((x - w, BACK - 0.45, z), (x + w, BACK - 0.06, z + h), 'ch_wood', colour=(236, 204, 160), skip='Yz', scale=0.8)
            small.wall((x - 0.07, BACK - 0.453, z + h * 0.3), (0.14, 0, 0), (0, 0, 0.14), 'ch_labels', uv=label_uv(LABELS[(i + level) % 16]))
        else:
            for dx in (-0.13, 0.13):
                jar(x + dx, BACK - 0.26, z, '', list(KINDS)[(i + level * 2 + (dx > 0)) % 6], 0.11, 0.34)
# Round bamboo trays on a rack, where peel and roots dry.
solid_thing('desk', (LEFT, 7.5, 0), (LEFT + 0.62, 8.8, 0.78))
wood_m.box((LEFT, 7.5, 0.73), (LEFT + 0.62, 8.8, 0.78), 'ch_wood', colour=MID, skip='x')
for y in (7.53, 8.71):
    wood_m.box((LEFT + 0.02, y, 0), (LEFT + 0.58, y + 0.06, 0.73), 'ch_wood', colour=DARK, skip='xzZ')
small.wall((LEFT + 0.1, 7.75, 0.786), (0.34, 0, 0), (0, 0.46, 0), 'ch_white', colour=(230, 222, 196))
small.round(LEFT + 0.3, 8.5, 0.78, 0.9, 0.04, 'ch_white', 8, colour=(236, 240, 244), lid=('ch_white', (60, 40, 30), (0, 0, 1, 1)))
for dx in (-0.015, 0.02):
    small.rod((LEFT + 0.3 + dx, 8.5, 0.85), (LEFT + 0.3 + dx * 4, 8.5, 1.05), 0.005, 'ch_wood', 3)
# The drying rack against the left side of the back room.
RX = (1.25, 2.65)
solid_thing('drying rack', (RX[0], PARTITION + 0.14, 0), (RX[1], PARTITION + 0.84, 1.7))
for x in (RX[0], RX[1] - 0.05):
    for y in (PARTITION + 0.14, PARTITION + 0.79):
        wood_m.box((x, y, 0), (x + 0.05, y + 0.05, 1.7), 'ch_wood', colour=DARK, skip='z')
for level, z in enumerate((0.45, 0.95, 1.45)):
    for y in (PARTITION + 0.14, PARTITION + 0.81):
        wood_m.box((RX[0], y, z - 0.04), (RX[1], y + 0.03, z), 'ch_wood', colour=DARK)
    for i, x in enumerate((1.6, 2.3)):
        small.round(x, PARTITION + 0.49, z, z + 0.05, 0.32, 'ch_wood', 10, r1=0.34, colour=LIGHTWOOD, lid=('ch_wood', MID, (0, 0, 1, 1)))
        heap(x, PARTITION + 0.49, z + 0.052, 0.3, 0.04, list(KINDS)[(level * 2 + i + 1) % 6], sides=10)
# The stove with the clay pot in which a prescription boils.
solid_thing('stove', (RIGHT - 0.6, 7.6, 0), (RIGHT, 9.1, 0.9))
IRON = (58, 58, 62)
wood_m.box((RIGHT - 0.58, 7.62, 0.14), (RIGHT, 9.08, 0.86), 'ch_white', colour=IRON, skip='X')
for x in (RIGHT - 0.56, RIGHT - 0.08):
    for y in (7.64, 9.0):
        wood_m.box((x, y, 0), (x + 0.06, y + 0.06, 0.14), 'ch_white', colour=IRON, skip='zZ')
wood_m.box((RIGHT - 0.62, 7.58, 0.86), (RIGHT, 9.12, 0.9), 'ch_metal', skip='X')
wood_m.wall((RIGHT - 0.585, 9.0, 0.24), (0, -0.62, 0), (0, 0, 0.45), 'ch_metal', colour=(120, 120, 126))
wood_m.wall((RIGHT - 0.585, 8.28, 0.24), (0, -0.56, 0), (0, 0, 0.45), 'ch_metal', colour=(120, 120, 126))
for y in (7.8, 8.1, 8.5, 8.85):
    small.box((RIGHT - 0.61, y - 0.025, 0.75), (RIGHT - 0.58, y + 0.025, 0.8), 'ch_white', colour=(214, 208, 196), skip='X')
# Tiles on the wall behind it, and a shelf with more clay pots.
wood_m.wall((RIGHT - 0.008, 9.2, 0.9), (0, -1.7, 0), (0, 0, 0.75), 'ch_floor', uv=(0, 0, 2.6, 1.15), colour=(236, 240, 236))
wood_m.box((RIGHT - 0.24, 7.6, 1.78), (RIGHT, 9.1, 1.82), 'ch_wood', colour=DARK, skip='X')
CLAY = (150, 96, 62)


def clay_pot(x, y, z, r, colour=CLAY):
    small.round(x, y, z, z + r * 0.45, r * 0.65, 'ch_white', 8, r1=r, colour=colour)
    small.round(x, y, z + r * 0.45, z + r * 1.2, r, 'ch_white', 8, r1=r * 0.75, colour=colour)
    small.round(x, y, z + r * 1.2, z + r * 1.35, r * 0.8, 'ch_white', 8, colour=(120, 76, 50), lid=('ch_white', (120, 76, 50), (0, 0, 1, 1)))


for i in range(5):
    clay_pot(RIGHT - 0.13, 7.75 + i * 0.3, 1.82, 0.1 + 0.015 * (i % 2))
for y in (7.98, 8.72):
    small.round(RIGHT - 0.32, y, 0.9, 0.915, 0.15, 'ch_white', 10, colour=(30, 30, 32), lid=('ch_white', (30, 30, 32), (0, 0, 1, 1)))
clay_pot(RIGHT - 0.32, 7.98, 0.915, 0.14)
small.rod((RIGHT - 0.44, 7.98, 1.0), (RIGHT - 0.58, 7.98, 1.05), 0.018, 'ch_white', 6, colour=(120, 76, 50), end_cap=True)
# A kettle on the other ring.
small.round(RIGHT - 0.32, 8.72, 0.915, 1.07, 0.13, 'ch_metal', 10, r1=0.09, lid=('ch_metal', (255, 255, 255), (0, 0, 1, 1)))
small.rod((RIGHT - 0.42, 8.72, 0.98), (RIGHT - 0.55, 8.72, 1.09), 0.014, 'ch_metal', 5)
small.rod((RIGHT - 0.32, 8.66, 1.07), (RIGHT - 0.32, 8.72, 1.17), 0.008, 'ch_white', 4, colour=(40, 36, 34))
small.rod((RIGHT - 0.32, 8.72, 1.17), (RIGHT - 0.32, 8.78, 1.07), 0.008, 'ch_white', 4, colour=(40, 36, 34))
# Bundles of stalks and strings of peel on a pole under the ceiling.
small.rod((3.3, 7.6, 2.95), (6.2, 7.6, 2.95), 0.02, 'ch_wood', 6, colour=DARK)
for x in (3.35, 6.15):
    small.rod((x, 7.6, 2.95), (x, 7.6, CEILING), 0.006, 'ch_white', 3, colour=(120, 110, 90))
for i in range(8):
    x = 3.6 + i * 0.33
    kind = ('root', 'leaf', 'mushroom', 'leaf', 'jujube', 'root', 'leaf', 'goji')[i]
    small.rod((x, 7.6, 2.95), (x, 7.6, 2.82), 0.004, 'ch_white', 3, colour=(150, 130, 100))
    low = 2.42 + 0.05 * (i % 3)
    small.round(x, 7.6, low, 2.82, 0.09, 'ch_goods', 6, r1=0.02, uv=goods_uv(kind))
    disc(x, 7.6, low, 0.09, 'ch_goods', goods_uv(kind))
# Two crates of stock.
for low, high in (((3.3, PARTITION + 0.14, 0), (3.95, PARTITION + 0.7, 0.45)), ((3.36, PARTITION + 0.16, 0.45), (3.9, PARTITION + 0.66, 0.8))):
    wood_m.box(low, high, 'ch_wood', colour=(236, 204, 150), skip='z', scale=1.4)
solid_boxes.append(('crates', np.array((3.3, 7.04, 0.0)), np.array((3.95, 7.6, 0.8))))
wood_m.stop((3.3, PARTITION + 0.14, 0), (3.95, PARTITION + 0.7, 0.8))
sack(5.75, 9.0, 'root', 0.26, 0.6)
sack(RIGHT - 0.3, 9.45, 'jujube', 0.25, 0.55)

# ---- lamps: green enamel shades on their cords.
for x, y in LAMPS:
    small.rod((x, y, LAMP_Z + 0.13), (x, y, CEILING), 0.006, 'ch_white', 4, colour=(60, 56, 54))
    small.round(x, y, LAMP_Z, LAMP_Z + 0.13, 0.2, 'ch_white', 10, r1=0.045, colour=(46, 96, 74))
    disc(x, y, LAMP_Z + 0.003, 0.195, 'ch_white', (0, 0, 1, 1), sides=10, colour=(255, 232, 176), light=1.1, glow=True)

joinery.make()
glass.make().flags = 0x200004  # seen from both sides, and drawn last
wood_m.make()
small.make()

# ---------------------------------------------------------------------------------------------------------------- things of the game


def stand(number, x, y, z=0.0, look=(0, -1)):
    """A model of the game with the middle of its box over (x, y) and its lowest point at z."""
    a = np.radians(np.degrees(np.arctan2(look[1], look[0])))
    turn = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])
    thing = p.add(number, (0, 0, 0))
    thing.rows = turn @ p.building.rows
    q = (p.building.local(np.vstack([thing.world(part.v) for part in thing.parts])) - ORIGIN) @ F.T
    move = np.array((x, y, z), float) - ((q.min(0) + q.max(0)) / 2 * (1, 1, 0) + (0, 0, q[:, 2].min()))
    thing.position = p.world(p.building.local(thing.position) + move @ F)[0]
    return thing


GRANDMOTHER = (TEA[0], TEA[1] + 0.78)
stand(1805, *GRANDMOTHER)
stand(1805, TEA[0] - 0.8, TEA[1])
stand(1805, LEFT + 0.95, 8.15)
# Two vases of the game: one beside the altar, one on the ledge end.
for x, y, z in ((AX0 - 0.35, PARTITION - 0.3, 0.0), (5.25, 1.02, LEDGE)):
    stand(14705, x, y, z)

# ---------------------------------------------------------------------------------------------------------------- door
p.door('shop', local((DOORWAY[0] - 0.03, DOOR_Y + 0.045, 0.0)), 270)

# ---------------------------------------------------------------------------------------------------------------- the building
# Cut out the painted glass and the painted door, and remove the collision inside the room.
holes = [((0.86, 0.45, SILL), (2.55, 0.80, HEAD)), ((2.79, 0.45, SILL), (3.28, 1.45, HEAD))]
holes += [((8.22 - high[0], low[1], low[2]), (8.22 - low[0], high[1], high[2])) for low, high in holes]
holes += [((DOORWAY[0], 1.0, -0.005), (DOORWAY[1], 1.75, DOOR_HIGH)), ((DOORWAY[0], 1.0, TRANSOM), (DOORWAY[1], 1.75, HEAD))]
room_cut = ((LEFT, 1.66, 0.03), (RIGHT, BACK, CEILING))
parts = []
for q in p.building.parts:
    for low, high in holes + [room_cut]:
        q = cut.part(q, low, high, rows=F, origin=ORIGIN)
    parts.append(q)
solid = p.building.collision
# The collision of the painted front is one solid surface. We remove all of it here and give our walls and ledges collision.
for low, high in (((LEFT, 0.45, -0.01), (RIGHT, BACK, CEILING)), ((DOORWAY[0] - 0.05, -0.5, -0.01), (DOORWAY[1] + 0.05, 1.7, DOOR_HIGH + 0.05))):
    solid = cut.collision(solid, low, high, rows=F, origin=ORIGIN)
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------------------- people
# (model, (x, y), height over a standing person, look, animation, what they do)
CROWD = [(57, (1.0, 4.2), 0.0, (1, 0), 'INT_SHOP, shop_cashier', 'Mr. Chan, the owner, behind the counter'),
         (53, GRANDMOTHER, 0.25, (0, -1), 'INT_OFFICE, OFF_Sit_Drink', 'his mother, with her tea at the table'),
         (224, (6.9, 5.35), 0.0, (1, 0), 'COP_AMBIENT, Coplook_think', 'a customer who looks at the teas')]

corners = np.array([world((x, y, z)) for x in (LEFT, RIGHT) for y in (0.0, BACK) for z in (-0.5, CEILING + 0.3)])
low, high = corners.min(0), corners.max(0)
p.ini = '''[Indoor.HerbShopChinatown]
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
Name=CSCHP
Sky=4
Windows=1
''' % (*low, *high)
p.ini += '\n[Crowd.HerbShopChinatown]\nCenter=%.2f,%.2f,%.2f\n' % tuple(world((4.1, 4.0, 1.0))) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %d\nPed%dAnim=%s\n' % (i + 1, model, *world((*at, 1.0 + up)), heading(*look), i + 1, anim)
    for i, (model, at, up, look, anim, _) in enumerate(CROWD))

# Customers from the street. Node 1 is inside the door.
MIDDLE = (DOORWAY[0] + DOORWAY[1]) / 2
NODES = ((MIDDLE, -1.2), (MIDDLE, 2.3), (2.9, 3.0), (2.8, 4.3), (5.35, 2.5), (5.35, 4.4), (6.9, 4.4), (5.5, 6.0), (2.9, 5.95))
way = lambda q: '%.2f,%.2f,%.2f' % tuple(world((*q, 1.0)))
EXITS = [(-17.0, -1.8), (25.0, -1.8)]
p.ini += '\n[Shop.HerbShopChinatown]\nCenter=%s\nPickRadius=30\nMax=2\nInterval=25,70\nOutside=1\n' % way((4.1, 3.0))
p.ini += ''.join('Exit%d=%s\n' % (i + 1, way(q)) for i, q in enumerate(EXITS))
p.ini += ''.join('Node%d=%s\n' % (i + 1, way(q)) for i, q in enumerate(NODES))
p.ini += 'Links=1-2,2-3,3-4,2-5,5-6,6-7,6-8,4-9\nSpot1=4, %d\nSpot2=7, %d\nSpot3=8, %d\nPay=3, %d\n' % (
    heading(-1, 0), heading(1, 0), heading(-1, 1), heading(-1, 0))

# ---------------------------------------------------------------------------------------------------------------- checks and pictures
p.street = world((MIDDLE, -1.5, 1.0))
p.goals = {name: world((*at, 0.5)) for name, at in {
    'inside the door': (MIDDLE, 2.3), 'at the counter': (2.7, 4.0), 'behind the counter': (1.0, 4.0), 'at the tea table': (5.35, 2.9),
    'at the tea shelves': (6.9, 5.3), 'at the altar': (2.7, 6.2), 'in the back room': (4.2, 8.4), 'at the desk': (2.0, 8.5),
    'at the stove': (6.9, 8.3)}.items()}


def opening(a, b, z0, z1, out, deep):
    """Tell the checks about an opening in a wall that runs from a to b, from `out` metres towards the street to `deep` into the room."""
    a3, b3 = np.array((*a, 0.0)), np.array((*b, 0.0))
    length = np.linalg.norm(b3 - a3)
    along = (b3 - a3) / length
    turn = np.array((along, np.cross((0, 0, 1.0), along), (0, 0, 1.0)))
    p.openings.append({'low': (0.0, -out, z0), 'high': (length, deep, z1), 'axis': 1, 'rows': turn @ F_ROWS, 'origin': world(a3)})


for k, (a, b) in enumerate(GLASS_RUNS):
    opening(a, b, TRANSOM if k == 4 else SILL, HEAD, 0.002, 0.002)
opening((DOORWAY[0], DOOR_Y), (DOORWAY[1], DOOR_Y), 0.0, DOOR_HIGH, -0.01, 0.08)
EYES = [world((*f, 1.65)) for f in ((MIDDLE, 2.2), (2.8, 2.4), (6.0, 2.2), (1.0, 3.5), (1.0, 6.4), (3.0, 6.0), (6.0, 5.5), (7.0, 3.9),
                                    (7.0, 6.4), (4.5, 7.9), (2.0, 8.6), (6.8, 8.6), (7.0, 7.6))]


def views(night=False):
    folder = p.save()
    things = p.things()

    def eye(e, t, size=(800, 500), fov=75, **kw):
        return scene.picture(things, world(e), world(t), size, fov, **kw)

    eye((6.9, 1.9, 2.5), (1.6, 6.4, 0.9), (1600, 900), 95).save(os.path.join(folder, 'progress.png'))
    shots = [eye((4.1, -9.0, 2.0), (4.1, 0, 2.2), fov=70), eye((-2.5, -4.0, 1.7), (4.0, 1.0, 1.6)),
             eye((4.1, 1.8, 1.7), (1.0, 5.5, 1.1), fov=90), eye((4.1, 1.8, 1.7), (6.5, 6.0, 1.1), fov=90),
             eye((3.3, 3.2, 1.7), (0.2, 4.6, 1.5), fov=80), eye((5.2, 1.9, 1.7), (7.6, 3.6, 0.8), fov=80),
             eye((4.3, 3.4, 1.8), (4.3, 6.9, 1.3), fov=80), eye((5.4, 4.2, 1.8), (8.1, 5.6, 1.4), fov=80),
             eye((4.3, 5.8, 1.7), (4.0, 1.0, 1.4), fov=90), eye((7.6, 6.2, 1.9), (2.0, 2.0, 1.0), fov=85),
             eye((7.0, 7.3, 1.9), (1.5, 9.6, 0.9), fov=90), eye((2.6, 8.2, 1.9), (8.0, 8.4, 0.8), fov=90),
             eye((2.9, 4.6, 1.6), (1.6, 3.6, 1.0), fov=70), eye((0.9, 6.4, 2.0), (2.0, 4.0, 0.9), fov=80),
             eye((1.8, -1.6, 1.7), (1.8, 1.0, 1.7), fov=85), eye((6.4, -1.6, 1.7), (6.4, 1.0, 1.7), fov=85),
             eye((4.1, -1.3, 1.6), (4.1, 1.6, 1.4), fov=80), eye((2.6, -0.3, 1.8), (4.6, 1.6, 1.5), fov=75),
             eye((4.1, 3.4, 1.7), (4.1, 1.6, 1.8), fov=90), eye((1.4, 2.6, 1.9), (2.2, 0.6, 1.3), fov=85),
             eye((4.1, 5.0, 40), (4.1, 5.05, 0), fov=20, cut=world((0, 0, 2.2))[2]),
             eye((4.1, 5.0, 40), (4.1, 5.05, 0), fov=20, cut=world((0, 0, 1.3))[2], collision=True)]
    sheet = Image.new('RGB', (1600, 500 * len(shots) // 2))
    for i, s in enumerate(shots):
        sheet.paste(s, (800 * (i % 2), 500 * (i // 2)))
    sheet.save(os.path.join(folder, 'views.png'))


def own_checks():
    out = []
    for model, (x, y), up, _, _, _ in CROWD:
        out += ['ped %d stands in %s' % (model, name) for name, lo, hi in solid_boxes
                if not up and lo[2] < 1.7 and hi[2] > 0.1 and lo[0] - 0.2 < x < hi[0] + 0.2 and lo[1] - 0.2 < y < hi[1] + 0.2]
    return out


if __name__ == '__main__':
    for t in p.things():
        for part in t.parts:
            for m in part.materials:
                if m['texture']:
                    txd.image(t.archive, m['texture'])
    views()
    if '--views' not in sys.argv:
        problems = p.check(EYES) + own_checks()
        print('\n'.join(problems) or 'every check passed')
        for model, at, up, look, anim, what in CROWD:
            print('ped %d %s at %s heading %d: %s' % (model, what, np.round(world((*at, 1.0 + up)), 2).tolist(), heading(*look), anim))
