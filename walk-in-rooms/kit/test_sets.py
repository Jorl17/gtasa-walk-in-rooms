"""Build every set of kit/sets.py in a small test room, run the checks of the kit and draw the catalogue.

    python kit/test_sets.py            every set, then out/_sets/catalogue.png
    python kit/test_sets.py bed booth  only these sets
    python kit/test_sets.py --sheet    only draw the sheet from the pictures

Nothing is saved for build.py. The pictures go to out/_sets/<set>/<variant>.png."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import dff
import pictures
import place as places
import scene
import sets

OUT = os.path.join(places.OUT, '_sets')
FIRST_NUMBER, BACK = 12560, 270  # BACK: the facing of a set on the back wall of the test room
HEIGHT, THICK = 2.8, 0.22  # THICK: from the wall of the room to the outside
UNDER = np.array([6000.0, 6000.0, 1000.0])  # the test rooms are far off the map, where the game has nothing


class Room(places.Place):
    """A place whose building is a plain room of width x depth: x from -width/2 to width/2, y from -depth to 0."""

    def __init__(self, name, width, depth, hole=None, spin=0):
        """hole: (width, sill, height) of a window hole in the middle of the back wall. spin: the building is turned by this."""
        shell = scene.Thing('testshell', '', UNDER, sets.turn(spin), [], col.Collision('testshell', 0))
        around, scene.around = scene.around, lambda *a, **k: [shell]
        try:
            super().__init__(name, 'testshell', (0, 0), FIRST_NUMBER)
        finally:
            scene.around = around
        shell.archive = self.archive
        self.width, self.depth = width, depth
        # The room is a thing of ours inside the building, as in a real place.
        walls = self.layer(0.0, 0.1, 0.0, hole, 'washapartwall1_256', 'ws_stationfloor', 'cj_white_wall2')
        self.make([walls.part()], (0, 0, 0), walls.collision)
        outer = self.layer(THICK - 0.1, THICK, 0.06, hole, 'mp_gs_kitchwall', 'mp_gs_kitchwall', 'mp_gs_kitchwall')
        part = outer.part()
        part.day = part.night = np.tile(np.array([[175, 175, 175, 255]], np.uint8), (len(outer.v), 1))
        shell.parts, shell.collision = [part], outer.collision
        self.sets.clear()

    def layer(self, inner, outer, below, hole, wall, floor, ceiling):
        """The walls of a room of the size of this one, from `inner` to `outer` metres outside its sides, with a floor whose
        top is `below` metres under the floor of the room."""
        m = sets.Set(self, 'shell', (0, 0, 0), BACK, 0).mesh
        w, d, h = self.width / 2, self.depth, HEIGHT
        a, b = inner, outer
        m.box((-w - b, -d - b, -below - 0.1), (w + b, b, -below), floor, tile=2.0, solid=True)
        m.box((-w - b, -d - b, h + below), (w + b, b, h + below + 0.1), ceiling, solid=True)
        paint = dict(texture=wall, tile=2.0, solid=True)
        low, high = -below, h + below
        for x0, x1 in ((-w - b, -w - a), (w + a, w + b)):
            m.box((x0, -d - b, low), (x1, b, high), **paint)
        m.box((-w - a, -d - b, low), (w + a, -d - a, high), **paint)
        if hole:
            half, sill, top = hole[0] / 2, hole[1], hole[1] + hole[2]
            for x0, x1, z0, z1 in ((-w - a, -half, low, high), (half, w + a, low, high), (-half, half, low, sill), (-half, half, top, high)):
                m.box((x0, a, z0), (x1, b, z1), **paint)
        else:
            m.box((-w - a, a, low), (w + a, b, high), **paint)
        return m

    def spot(self, x, y):
        return self.world((x, y, 0.1))[0]


def wall_set(function, **options):
    """A set on the middle of the back wall."""
    return lambda room: function(room, (0, 0, 0), BACK, **options)


def stools_at_counter(colour, stool_colour, high):
    def build(room):
        sets.counter(room, (0, -0.6, 0), BACK, width=3.4, front_colour=colour, height=1.08 if high else 0.95, till=False, items=('jar', 'donuts'))
        sets.stools(room, (0, -1.22, 0), BACK, count=4, colour=stool_colour, high=high, seed=3)
    return build


def view_of_the_state(seed):
    """A photo of the game for a frame."""
    eyes = (((-2000, -1500, 250), (-2320, -1636, 480)), ((-2950, 1150, 60), (-2680, 1600, 90)))
    return pictures.photo(*eyes[seed], size=(384, 288), radius=350)


def two_pictures(first):
    def build(room):
        if first:
            sets.picture(room, (-0.55, 0, 0), BACK, image=view_of_the_state(0), width=0.8, height=0.6, mount=0.05)
            sets.picture(room, (0.55, 0, 0), BACK, game='cj_painting1', width=0.5, height=0.5, frame=(60, 45, 35))
        else:
            sets.picture(room, (-0.5, 0, 0), BACK, image=view_of_the_state(1), width=0.9, height=0.65, frame=(200, 165, 80), border=0.06)
            sets.picture(room, (0.65, 0, 0), BACK, game='cj_painting18', width=0.55, height=0.55, z=1.45)
    return build


def trim_room(**options):
    def build(room):
        sets.trim(room, (0, 0, 0), BACK, room.width, room.depth, HEIGHT, gaps=(('back', -0.5, 0.5, 2.1),), **options)
    return build


def lamps(style, **options):
    return lambda room: sets.ceiling_lamps(room, (0, -room.depth / 2, 0), BACK, HEIGHT, style=style, **options)


def shop(room):
    """Sets on all four directions in one room."""
    w, d = room.width / 2, room.depth
    sets.window(room, (0, 0, 0), BACK, wall=THICK, drapes='open')
    sets.booth(room, (-2.6, 0, 0), BACK, colour=(70, 120, 80), seed=1)
    sets.picture(room, (2.3, 0, 0), BACK, game='cj_painting18')
    sets.shelves(room, (-w, -4.0, 0), 0, units=3, seed=11)
    sets.drinks_machine(room, (w, -1.9, 0), 180)
    sets.counter(room, (w - 1.15, -4.6, 0), 180, front='mp_diner_woodwall', seed=2)
    sets.ceiling_lamps(room, (0, -d / 2, 0), BACK, HEIGHT, columns=2, rows=2, spacing=(3.0, 2.6))
    sets.trim(room, (0, 0, 0), BACK, room.width, d, HEIGHT)


def variant(build, width=4.6, depth=4.2, eye=(-1.3, -3.9, 1.75), target=(0, -0.5, 0.85), fov=75, goals=(), hole=None, spin=0,
            explain=()):
    return dict(build=build, width=width, depth=depth, eye=eye, target=target, fov=fov, goals=goals, hole=hole, spin=spin,
                explain=explain)


def window_variant(width, sill, height, **options):
    return variant(wall_set(sets.window, width=width, sill=sill, height=height, wall=THICK, **options), hole=(width, sill, height),
                   eye=(-1.2, -2.8, 1.65), target=(0, 0, 1.4), fov=70)


def check_zone(room, corner):
    """Compute the spot of the scene from the text of the zone, and check that the box has it with 1 m around it and does not
    leave the room by more than a wall."""
    values = dict(line.split('=', 1) for line in corner.zone.split() if '=' in line and not line.startswith('Anchor'))
    anchor = [float(v) for v in corner.zone.split('Anchor=')[1].split('\n')[0].split(',')]
    box = [float(v) for v in corner.zone.split('Box=')[1].split('\n')[0].split(',')]
    a = np.radians(float(values['Rotation']))
    dx, dy = 258.151 - anchor[0], -39.958 - anchor[1]  # from the anchor to the spot, in the room of the game
    spot = np.array([anchor[3] + dx * np.cos(a) - dy * np.sin(a), anchor[4] + dx * np.sin(a) + dy * np.cos(a)])
    assert np.linalg.norm(spot - room.world(corner.spot)[0][:2]) < 0.02, 'the spot of the set is not the spot of the zone'
    low, high = np.array(box[0:2]), np.array(box[3:5])
    assert (low <= spot - 1 + 0.01).all() and (high >= spot + 1 - 0.01).all(), 'the box does not reach 1 m around the spot'
    for x in (low[0], high[0]):
        for y in (low[1], high[1]):
            q = room.building.local(np.array([[x, y, room.building.position[2]]]))[0]
            assert abs(q[0]) < room.width / 2 + 0.3 and -room.depth - 0.3 < q[1] < 0.3, 'a corner of the zone is outside the room'
    print('   zone %.2f x %.2f m, rotation %s' % (*(high - low), values['Rotation']))


def corner(eye=(-1.45, -4.8, 1.75), target=(0.4, -1.0, 1.0), spin=0, width=3.4, **options):
    def build(room):
        check_zone(room, sets.changing_corner(room, (0, 0, 0), BACK, width=room.width, **options))
    return variant(build, width, 5.0, eye=eye, target=target, fov=80, goals=((1.0, -0.5), (0.0, -2.2)), spin=spin)


SETS = {
    'together': {
        **{label: variant(shop, 8.0, 7.0, eye=eye, target=target, fov=92, goals=((3.45, -4.6), (0, -1.5), (-2.6, -3.0)),
                          hole=(1.4, 0.95, 1.25))
           for label, eye, target in (('shop', (-2.9, -6.6, 2.3), (0.9, -2.2, 0.7)),
                                      ('shop, from the other side', (2.6, -6.6, 2.3), (-1.4, -2.4, 0.7)))},
        'turned by 37 degrees': variant(shop, 8.0, 7.0, eye=(-2.9, -6.6, 2.3), target=(0.9, -2.2, 0.7), fov=92, spin=37,
                                        goals=((3.45, -4.6), (0, -1.5), (-2.6, -3.0)), hole=(1.4, 0.95, 1.25)),
    },
    'counter': {
        'shop': variant(lambda r: sets.counter(r, (0, -0.9, 0), BACK, items=('bell', 'papers', 'coffee')), eye=(-1.8, -3.6, 1.8), goals=((1.8, -0.4),)),
        'clerk side': variant(lambda r: sets.counter(r, (0, -0.9, 0), BACK, width=3.0, front='mp_diner_woodwall', style='slats',
                                                     items=('jar', 'donuts'), seed=5), eye=(1.9, -0.25, 1.9), target=(0, -1.4, 0.7), fov=85),
    },
    'front_desk': {
        'office': variant(lambda r: sets.front_desk(r, (0, -0.9, 0), BACK), eye=(-1.7, -3.5, 1.8), goals=((1.8, -0.4),)),
        'worker side': variant(lambda r: sets.front_desk(r, (0, -0.9, 0), BACK, width=2.0, panel=(125, 70, 55), items=('screen', 'tray', 'phone'), seed=4),
                               eye=(1.6, -0.15, 1.95), target=(-0.1, -1.4, 0.7), fov=85),
    },
    'shelves': {
        'grocery': variant(wall_set(sets.shelves, units=3, goods=('tins', 'jars', 'cans', 'cereal'))),
        'parcels': variant(wall_set(sets.shelves, units=2, goods=('parcels',), frame='cj_wood1', colour=(255, 255, 255), empty=0.2, seed=8)),
        'liquor': variant(wall_set(sets.shelves, units=2, goods=('bottles', 'bottles', 'soap'), levels=4, colour=(90, 90, 95), seed=2)),
        'bottles with other goods': variant(wall_set(sets.shelves, units=3, goods=('bottles', 'tins', 'jars'), empty=0.5, seed=1)),
        'food': variant(wall_set(sets.shelves, units=3, goods=('soup', 'preserves', 'bread', 'sweets'), seed=4)),
        'old and new mixed': variant(wall_set(sets.shelves, units=3, goods=('parcels', 'tools', 'jars', 'paint'), seed=6)),
        'household': variant(wall_set(sets.shelves, units=3, goods=('paper', 'cleaning', 'paint', 'tools'), seed=5)),
    },
    'fittings': {
        'cooker tap cups': variant(lambda room: (
            sets.cooker(room, (-0.7, 0, 0), BACK), sets.tap(room, (0.3, -0.06, 0.9), BACK),
            sets.cup(room, (0.6, -0.3, 0.9), BACK), sets.cup(room, (0.8, -0.3, 0.9), BACK, mug=True, colour=(60, 110, 170)), sets.telephone(room, (0.6, -0.3, 1.2), BACK)),
            eye=(0.2, -1.6, 1.7), target=(-0.2, -0.2, 0.8), fov=65),
        'bottles for a cooler': variant(lambda room: sets.drinks(room, (0, -0.4, 0), BACK, 0.9, (0.3, 0.75, 1.2)),
                                        eye=(0.3, -1.6, 1.4), target=(0, -0.3, 0.7), fov=60),
    },
    'drinks_machine': {
        'sprunk and snacks': variant(wall_set(sets.drinks_machine, kinds=('sprunk', 'snacks'))),
        'soda': variant(wall_set(sets.drinks_machine, kinds=('soda',), seed=3)),
    },
    'booth': {
        'game booth': variant(wall_set(sets.booth, plates=2), eye=(-1.6, -3.3, 1.9)),
        'teal': variant(wall_set(sets.booth, colour=(70, 165, 160), plates=2, seed=7), eye=(-1.6, -3.3, 1.9)),
        'red': variant(wall_set(sets.booth, colour=(170, 50, 45), table=(225, 215, 190), plates=1, seed=2), eye=(1.5, -3.2, 1.9)),
    },
    'stools': {
        'diner': variant(stools_at_counter((255, 255, 255), None, True), goals=((2.0, -0.3),)),
        'own low': variant(stools_at_counter((190, 205, 215), (60, 130, 140), False), goals=((2.0, -0.3),)),
    },
    'washers': {
        'washers': variant(wall_set(sets.washers, count=4)),
        'dryers': variant(wall_set(sets.washers, count=4, dryers=True, seed=2)),
    },
    'bathroom': {
        'cabinet': variant(wall_set(sets.bathroom), 2.2, 2.8, eye=(-0.75, -2.6, 1.8), target=(0, -0.2, 0.8), goals=((0, -1.6),)),
        'tub and mirror': variant(wall_set(sets.bathroom, width=3.6, mirror='real', basin=2523, tiles='tiletop', towel=(190, 90, 80), tub=True, seed=4),
                                  3.6, 3.0, eye=(-0.9, -2.8, 1.85), target=(0.1, -0.2, 0.7), fov=85, goals=((0, -1.6),)),
    },
    'kitchen': {
        'steel': variant(wall_set(sets.kitchen), 6.0, 4.2, eye=(-2.0, -3.6, 1.8), goals=((0, -2.0),)),
        'green': variant(wall_set(sets.kitchen, units=('small', 'sink', 'washer', 'fridge'), style='green', splash='tiletop', seed=3), 6.0,
                         eye=(1.8, -3.5, 1.8), goals=((0, -2.0),)),
        'marble': variant(wall_set(sets.kitchen, units=('fridge', 'unit', 'sink', 'washer'), style='marble', wall_shelf=False, seed=9), 6.0,
                          eye=(-1.8, -3.5, 1.8), goals=((0, -2.0),)),
    },
    'bed': {
        'plaid': variant(wall_set(sets.bed, stands=2), 5.0, 4.8, eye=(-1.8, -4.3, 2.0), target=(0, -1.0, 0.5), goals=((-2.0, -1.0),)),
        'wooden': variant(wall_set(sets.bed, model=2302, rug='ah_bantisto', shade=(160, 90, 70), seed=6), 5.0, 4.8, eye=(1.8, -4.3, 2.0),
                          target=(0, -1.0, 0.5), goals=((-2.0, -1.0),)),
    },
    'changing_corner': {
        'panelled': corner(),
        'painted, the clothes': corner(eye=(-1.3, -2.5, 1.7), target=(0.8, -0.6, 0.9), wall='washapartwall1_256', colour=(160, 190, 185),
                                        clothes=(2378, 2374), seed=2),
        'turned by 37 degrees': corner(spin=37, width=3.8, floor=(-1.9, 1.9, 3.7), seed=5),
    },
    'window': {
        'drapes': window_variant(1.4, 0.95, 1.25),
        'wide half': window_variant(2.0, 0.9, 1.3, panes=3, drapes='half', cloth='mp_cloth_subwall', cloth_colour=(175, 120, 90),
                                    frame=(120, 90, 65)),
        'blind': window_variant(1.0, 1.0, 1.2, panes=1, drapes='blind', seed=3),
        'high blind': window_variant(1.4, 1.35, 1.3, drapes='blind', seed=1),
    },
    'picture': {
        'photo and cat': variant(two_pictures(True), eye=(-0.3, -2.0, 1.65), target=(0, 0, 1.55), fov=65),
        'gold and flowers': variant(two_pictures(False), eye=(0.5, -2.0, 1.65), target=(0, 0, 1.5), fov=65),
    },
    'trim': {
        'wainscot': variant(trim_room(wainscot='ah_pnwainscot12'), eye=(-1.7, -3.7, 1.7), target=(0.8, -0.5, 1.1), fov=90),
        'painted': variant(trim_room(wainscot='cj_white_wall2', colour=(150, 180, 165)), eye=(1.7, -3.7, 1.7), target=(-0.8, -0.5, 1.1), fov=90),
    },
    'ceiling_lamps': {
        'panel': variant(lamps('panel', columns=2, rows=2), eye=(-1.6, -3.9, 1.3), target=(0.2, -1.6, 2.3), fov=85),
        'shade': variant(lamps('shade'), eye=(-1.6, -3.9, 1.5), target=(0, -1.8, 2.2)),
        'bulb': variant(lamps('bulb'), eye=(-1.6, -3.9, 1.5), target=(0, -1.8, 2.2)),
    },
}


def run(name, label, number, v):
    letters = 'Test' + chr(65 + number // 26) + chr(65 + number % 26)
    room = Room(letters, v['width'], v['depth'], v['hole'], v['spin'])
    result = v['build'](room)
    depth = v['depth']
    room.street = room.spot(0, -depth + 0.35)
    room.goals = {'the door side': room.spot(0.6, -depth + 0.6)}
    for i, (x, y) in enumerate(v['goals']):
        room.goals['place %d' % (i + 1)] = room.spot(x, y)
    for words, reason in v['explain']:
        room.explain(words, reason)
    eyes = [room.world((x, y, 1.6))[0] for x, y in ((0, -depth + 0.4), (-v['width'] / 2 + 0.3, -depth + 0.4))]
    if not room.room:
        raise AssertionError('the set added nothing')
    problems = sets.clashes(room) + room.check(eyes)
    for problem in problems:
        print('   %s / %s: %s' % (name, label, problem))
    if not problems:
        print('%s / %s: checks passed, %d models' % (name, label, room.used))
    folder = os.path.join(OUT, name)
    os.makedirs(folder, exist_ok=True)
    eye, target = (room.world(q)[0] for q in (v['eye'], v['target']))
    scene.picture(as_drawn(room), eye, target, (640, 440), v['fov']).save(os.path.join(folder, label + '.png'))


def as_drawn(room):
    """The things of the room, for a picture. The game multiplies a texture by the colour of its points. The pictures of the kit
    add a third of the texture to that, which would make our coloured faces look pale, so we take it out of the colours of the
    models of the sets."""
    ours = {id(thing) for thing, _ in room.__dict__.get('set_models', {}).values()}
    out = []
    for t in room.things():
        if id(t) in ours:
            parts = [dff.Part(p.v, p.t, p.mat, p.materials, p.uv, p.normal,
                              np.hstack([(p.day[:, :3] / 175 - 0.35) / 0.91 * 255, p.day[:, 3:]]), p.night) for p in t.parts]
            t = scene.Thing(t.name, t.archive, t.position, t.rows, parts, t.collision, t.number)
        out.append(t)
    return out


def check_clashes():
    """Check that clashes() reports a rack before a window, and nothing for a rack beside it."""
    for x, expected in ((0.0, True), (2.2, False)):
        room = Room('Testclash', 7.0, 4.2)
        sets.window(room, (0, 0, 0), BACK, wall=THICK, glass=False, opening=False)
        sets.shelves(room, (x, 0, 0), BACK, units=1)
        assert bool(sets.clashes(room)) == expected, 'clashes() with a rack at %.1f m: %s' % (x, sets.clashes(room))
    room = Room('Testshallow', 3.4, 5.0)
    sets.changing_corner(room, (0, 0, 0), BACK, width=3.4, behind=0.9)
    assert any('behind the door' in problem for problem in sets.clashes(room)), 'a shallow corner is not reported'


def check_sill():
    """The back of a window sill is closed where it is higher than the lining behind it."""
    room = Room('Testsill', 4.0, 4.0)
    sets.window(room, (0, 0, 0), BACK, width=1.4, sill=1.0, height=1.2, wall=THICK, drapes=None, glass=False)
    part = room.new[-1].parts[0]
    v = part.v[part.t]
    outwards = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])[:, 1] > 1e-6
    behind = v[outwards & (abs(v[:, :, 1]) < 1e-6).all(1)].reshape(-1, 3)
    assert len(behind) and np.allclose((behind[:, 2].min(), behind[:, 2].max()), (1.035, 1.045)), 'people in the street look into the sill'


def check_vessel():
    """The filling of a vessel meets the inner side: its corners lie on the wall, at the height of the filling."""
    room = Room('Testvessel', 4.0, 4.0)
    mesh = sets.Set(room, 'bowl', (0, 0, 0), BACK, 0).mesh
    inner = mesh.vessel((0, 0, 1.0), 0.1, 0.05, 0.09, 0.04, (250, 250, 250), (180, 100, 50))
    assert np.isclose(inner, 0.066), 'the filling has the radius %s' % inner
    surface = np.array([q for q, n in zip(mesh.v, mesh.normal) if n[2] > 0.99])
    assert np.allclose(surface[:, 2], 1.04) and np.allclose(np.linalg.norm(surface[:, :2], axis=1), inner), 'the filling is misplaced'
    wall = np.array([q for q in mesh.v if not np.isclose(q[2], 1.04)])
    for x, y, z in surface:
        side = wall[np.isclose(np.arctan2(wall[:, 1], wall[:, 0]), np.arctan2(y, x))]
        radius = np.interp(z, *zip(*sorted((q[2], np.hypot(q[0], q[1])) for q in side)))
        assert np.isclose(radius, inner), 'the filling does not meet the wall'


def check_back_panel():
    """The white back panel of a rack does not reach the outer faces of the end panels."""
    for double in (False, True):
        room = Room('Testpanel', 4.0, 4.0)
        s = sets.shelves(room, (0, 0, 0), BACK, units=2, double=double, goods=('tins',), frame='cj_wood1')
        part = room.new[-1].parts[0]
        names = [m['texture'] for m in part.materials]
        white = part.v[part.t[part.mat == names.index(sets.WHITE)]].reshape(-1, 3)
        across = (room.new[-1].world(white) - s.world(0, 0)) @ (s.world(1, 0) - s.world(0, 0))
        assert np.abs(across).max() < 1.0 - 0.002, 'the back panel shows on the ends'


def check_hidden_face():
    """A set with only collision boxes, away from its origin, shows no face outside of what is solid."""
    room = Room('Testblocker', 4.0, 4.0)
    s = sets.Set(room, 'blocker', (9.0, 9.0, 0), BACK, 0)
    s.mesh.solid((-8.0, -10.0, 0), (-7.0, -9.0, 1.0))
    s.mesh.make()
    thing = room.new[-1]
    shown = thing.world(thing.parts[0].v)
    low, high = np.sort([s.world(-8.0, -10.0, -0.1), s.world(-7.0, -9.0, 1.0)], axis=0)
    assert ((shown > low - 0.01) & (shown < high + 0.01)).all(), 'a face stands away from the collision'


def check_collision():
    """Check that everything solid that was added to a mesh is in the model: faces, boxes and spheres, also turned."""
    for facing in (BACK, 30):
        room = Room('Testsolid', 4.0, 4.0)
        s = sets.Set(room, 'ramp', (0.5, -1.0, 0), facing, 0)
        ramp = np.array([(0, 0, 0), (1, 0, 0), (1, 1, 0.5)], float)
        s.mesh.collision.add_faces(ramp, np.array([(0, 1, 2)]), 7)
        s.mesh.collision.spheres.append((0.0, 0.0, 1.0, 0.2, 0, 0, 187, 0))
        s.mesh.make()
        solid = room.new[-1].collision
        assert len(solid.t) == 1 and solid.mat[0] == 7 and len(solid.spheres) == 1, 'collision is lost at facing %d' % facing
        for i, corner in zip(solid.t[0], ramp[[2, 1, 0]]):
            assert np.allclose(room.new[-1].world(solid.v[i]),
                               s.world(*corner)), 'a face of the collision is in the wrong place at facing %d' % facing
        assert np.allclose(room.new[-1].world(np.array(solid.spheres[0][:3])), s.world(0, 0, 1.0)), 'a sphere is in the wrong place'


def sheet():
    wide, high, head = 480, 330, 26
    rows = list(SETS.items())
    out = Image.new('RGB', (wide * 3, (high + head) * len(rows)), (250, 250, 250))
    draw = ImageDraw.Draw(out)
    font = ImageFont.truetype('arial.ttf', 18)
    for row, (name, variants) in enumerate(rows):
        for column, label in enumerate(variants):
            path = os.path.join(OUT, name, label + '.png')
            x, y = column * wide, row * (high + head)
            draw.text((x + 8, y + 3), '%s: %s' % (name, label), (0, 0, 0), font)
            if os.path.exists(path):
                out.paste(Image.open(path).resize((wide - 4, high), Image.LANCZOS), (x + 2, y + head))
    out.save(os.path.join(OUT, 'catalogue.png'))


def check_variety():
    """Checks for the new variety sets: triangle budgets, texture sizes, solid collision, till directions and valid textures."""
    import seats
    import textures as tex_check

    # 1. Procedural textures stay at most 128 x 128.
    for fn in (sets._tin_ceil_image, sets._cinder_image, sets._clay_image):
        im = fn()
        assert max(im.size) <= 128, '%s is larger than 128x128: %s' % (fn.__name__, im.size)

    def count_tris(room):
        return sum(len(p.t) for t in room.new for p in t.parts)

    def base_tris():
        r = Room('Testbase', 4.6, 4.2)
        return count_tris(r)

    shell_tris = base_tris()

    # 2. Every ceiling_lamps style (new), wall_lamp style and standard_lamp style <= 400 tris per lamp.
    for style in ('globe', 'tube', 'dish', 'dome', 'cage', 'lantern'):
        r = Room('Testlamp', 4.6, 4.2)
        sets.ceiling_lamps(r, (0, -2.1, 0), BACK, HEIGHT, rows=1, columns=1, style=style)
        tris = count_tris(r) - shell_tris
        print('   lamp   %-18s %3d tris' % ('ceiling:' + style, tris))
        assert 0 < tris <= 400, 'ceiling_lamps %s has %d triangles (limit 400)' % (style, tris)
        assert not tex_check.missing(r), 'missing texture in ceiling_lamps %s: %s' % (style, tex_check.missing(r))
    for style in ('sconce', 'bulkhead', 'lantern'):
        r = Room('Testwlp', 4.6, 4.2)
        sets.wall_lamp(r, (0, 0, 0), BACK, style=style)
        tris = count_tris(r) - shell_tris
        print('   lamp   %-18s %3d tris' % ('wall:' + style, tris))
        assert 0 < tris <= 400, 'wall_lamp %s has %d triangles (limit 400)' % (style, tris)
        assert not tex_check.missing(r), 'missing texture in wall_lamp %s: %s' % (style, tex_check.missing(r))
    for style in ('shade', 'uplight'):
        r = Room('Testslp', 4.6, 4.2)
        sets.standard_lamp(r, (0, -2.0, 0), BACK, style=style)
        tris = count_tris(r) - shell_tris
        print('   lamp   %-18s %3d tris' % ('standard:' + style, tris))
        assert 0 < tris <= 400, 'standard_lamp %s has %d triangles (limit 400)' % (style, tris)
        assert any(len(t.collision.boxes) for t in r.new[1:]), 'standard_lamp %s is not solid' % style
        assert not tex_check.missing(r), 'missing texture in standard_lamp %s: %s' % (style, tex_check.missing(r))

    # 3. Every ceiling style has solid collision and valid textures.
    for style in ('boards', 'beams', 'tin', 'trusses', 'concrete', 'plaster'):
        r = Room('Testceil', 5.0, 4.2)
        sets.ceiling(r, (-2.5, -4.2), (2.5, 0.0), 2.75 if style != 'trusses' else 2.2, style=style)
        assert len(r.new) >= 2 and any(len(t.collision.boxes) for t in r.new[1:]), 'ceiling %s lacks collision' % style
        assert not tex_check.missing(r), 'missing texture in ceiling %s: %s' % (style, tex_check.missing(r))

    # 4. Every wall_finish style (including 3 paper patterns & upright/lying boards).
    wall_cases = [
        ('paper', dict(pattern='damask')), ('paper', dict(pattern='stripe')), ('paper', dict(pattern='floral')),
        ('brick', {}), ('boards', dict(upright=False)), ('boards', dict(upright=True)),
        ('tiles', {}), ('block', {}), ('clay', {}),
    ]
    for style, opts in wall_cases:
        r = Room('Testwall', 4.6, 4.2)
        sets.wall_finish(r, (0, 0, 0), BACK, 4.0, HEIGHT, style=style, **opts)
        assert any(len(t.collision.boxes) for t in r.new[1:]), 'wall_finish %s lacks collision' % style
        assert not tex_check.missing(r), 'missing texture in wall_finish %s: %s' % (style, tex_check.missing(r))

    # 5. Every new counter style <= 900 tris, solid collision, valid textures.
    for style in ('glass_case', 'bar', 'hatch', 'steel_kitchen', 'post_office', 'low_desk'):
        r = Room('Testctr', 5.0, 4.6)
        sets.counter(r, (0, -1.0, 0), BACK, width=2.4, style=style, till=False)
        tris = count_tris(r) - shell_tris
        assert 0 < tris <= 900, 'counter %s has %d triangles (limit 900)' % (style, tris)
        assert any(len(t.collision.boxes) for t in r.new[1:]), 'counter %s lacks collision' % style
        assert not tex_check.missing(r), 'missing texture in counter %s: %s' % (style, tex_check.missing(r))
        print('   counter %-14s %3d tris' % (style, tris))

    # 6. Four tills/cash boxes other than 2369 face the clerk properly.
    for kind in sets.TILLS:
        r = Room('Testtill', 4.6, 4.2)
        sets.counter(r, (0, -1.2, 0), BACK, width=2.2, style='plain', till=kind, items=())
        r.goals = {'clerk': r.spot(0, -0.6)}
        bad = [p for p in seats.check(r) if 'till' in p]
        assert not bad, 'till %s faces the wrong way: %s' % (kind, bad)
        assert not any(t.number == 2369 for t in r.room), 'till %s still uses model 2369' % kind
        assert not tex_check.missing(r), 'missing texture in till %s: %s' % (kind, tex_check.missing(r))
    # Standalone till() faces `facing`.
    for kind in sets.TILLS:
        r = Room('Testtillo', 4.6, 4.2)
        sets.till(r, (0, -2.0, 0.9), BACK, kind=kind)
        r.goals = {'clerk': r.spot(0, -2.8)}
        bad = [p for p in seats.check(r) if 'till' in p]
        assert not bad, 'standalone till %s faces the wrong way: %s' % (kind, bad)
    print('   variety checks passed')


def _variety_cell(room, eye, target, fov=70, size=(360, 260)):
    eye, target = (room.world(q)[0] for q in (eye, target))
    return scene.picture(as_drawn(room), eye, target, size, fov)


def _variety_sheet(name, cells, cols=3, cw=380, ch=270, head=28):
    rows = (len(cells) + cols - 1) // cols
    out = Image.new('RGB', (cols * cw, rows * (ch + head)), (246, 246, 244))
    draw = ImageDraw.Draw(out)
    font = ImageFont.truetype('arialbd.ttf', 16)
    for i, (title, img) in enumerate(cells):
        r, c = divmod(i, cols)
        x, y = c * cw, r * (ch + head)
        draw.text((x + 8, y + 5), title, (25, 25, 28), font)
        out.paste(img.resize((cw - 6, ch), Image.LANCZOS), (x + 3, y + head))
    path = os.path.join(places.OUT, 'variety_%s.png' % name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path)
    print('saved %s' % path)


def render_variety():
    """Render one comparison sheet out/variety_<group>.png for each new group."""
    # Lamps: 6 ceiling_lamps + 3 wall_lamp + 2 standard_lamp (11 items, 4 cols).
    lamp_cells = []
    for style in ('globe', 'tube', 'dish', 'dome', 'cage', 'lantern'):
        r = Room('Vl', 3.4, 3.4)
        sets.ceiling_lamps(r, (0, -1.7, 0), BACK, HEIGHT, rows=1, columns=1, style=style)
        lamp_cells.append(('ceiling: ' + style, _variety_cell(r, (-0.75 if style == 'cage' else -0.95, -2.55 if style == 'cage' else -3.1, 2.25 if style == 'cage' else 1.95), (0, -1.7, 2.52 if style == 'cage' else 2.48), fov=60 if style == 'cage' else 68, size=(420, 300))))
    for style in ('sconce', 'bulkhead', 'lantern'):
        r = Room('Vw', 3.0, 3.0)
        sets.wall_lamp(r, (0, 0, 0), BACK, z=1.85, style=style)
        lamp_cells.append(('wall: ' + style, _variety_cell(r, (-0.55, -1.35, 1.72), (0, -0.05, 1.88), fov=58, size=(420, 300))))
    for style in ('shade', 'uplight'):
        r = Room('Vs', 3.4, 3.8)
        sets.standard_lamp(r, (0, -1.2, 0), BACK, style=style)
        lamp_cells.append(('standard: ' + style, _variety_cell(r, (-1.1, -3.5, 1.15), (0, -1.2, 0.92), fov=68, size=(420, 300))))
    _variety_sheet('lamps', lamp_cells, cols=4, cw=360, ch=255)

    # Ceilings: all 6 styles looking upward across a wide room (trusses uses raised open room shell).
    ceil_cells = []
    for style in ('boards', 'beams', 'tin', 'trusses', 'concrete', 'plaster'):
        r = Room('Vc', 5.2, 4.6)
        if style == 'trusses':
            # Replace both room shell and outer shell ceiling so the pitched roof rises unobstructed.
            r.building.parts = []
            m = sets.Set(r, 'tall', (0, 0, 0), BACK, 0).mesh
            w, d, h = 2.6, 4.6, 4.2
            m.box((-w, -d, -0.1), (w, 0, 0), 'ws_stationfloor', tile=2.0)
            m.box((-w - 0.1, -d, 0), (-w, 0, h), 'washapartwall1_256', tile=2.0)
            m.box((w, -d, 0), (w + 0.1, 0, h), 'washapartwall1_256', tile=2.0)
            m.box((-w, 0, 0), (w, 0.1, h), 'washapartwall1_256', tile=2.0)
            r.new[0].parts = [m.part()]
            sets.ceiling(r, (-2.6, -4.6), (2.6, 0.0), 2.3, style=style)
            img = _variety_cell(r, (-1.8, -4.1, 1.35), (0.2, -1.0, 2.85), fov=88, size=(480, 340))
        else:
            sets.ceiling(r, (-2.6, -4.6), (2.6, 0.0), 2.76, style=style)
            img = _variety_cell(r, (-1.8, -4.1, 1.25), (0.3, -1.0, 2.72), fov=86, size=(480, 340))
        ceil_cells.append(('ceiling: ' + style, img))
    _variety_sheet('ceiling', ceil_cells, cols=3, cw=460, ch=320)

    # Wall finishes: 3 papers + brick + boards (lying & upright) + tiles + block + clay.
    wall_cells = []
    wall_defs = [
        ('paper: damask', 'paper', dict(pattern='damask')),
        ('paper: stripe', 'paper', dict(pattern='stripe')),
        ('paper: floral', 'paper', dict(pattern='floral')),
        ('brick', 'brick', {}),
        ('boards (lying)', 'boards', dict(upright=False)),
        ('boards (upright)', 'boards', dict(upright=True)),
        ('tiles', 'tiles', {}),
        ('block', 'block', {}),
        ('clay', 'clay', {}),
    ]
    for label, style, opts in wall_defs:
        r = Room('Vwf', 4.4, 4.0)
        sets.wall_finish(r, (0, 0, 0), BACK, 4.4, HEIGHT, style=style, **opts)
        wall_cells.append((label, _variety_cell(r, (-1.0, -3.1, 1.45), (0.15, 0, 1.35), fov=66, size=(420, 300))))
    _variety_sheet('wall_finish', wall_cells, cols=3, cw=400, ch=285)

    # Counters: all 6 new styles from a 3/4 customer view showing key silhouettes.
    ctr_cells = []
    for style in ('glass_case', 'bar', 'hatch', 'steel_kitchen', 'post_office', 'low_desk'):
        r = Room('Vct', 5.0, 4.4)
        sets.counter(r, (0, -0.9, 0), BACK, width=2.6, style=style, till='brass' if style in ('bar', 'post_office') else 'cash_box' if style == 'low_desk' else 'pos',
                     items=('bell',))
        ctr_cells.append((style, _variety_cell(r, (-1.95, -3.55, 1.62), (0.1, -1.25, 0.92), fov=72, size=(480, 340))))
    _variety_sheet('counter', ctr_cells, cols=3, cw=460, ch=320)

    # Tills: all 4 new tills from operator/key side AND 3/4 back/customer side.
    till_cells = []
    for kind in sets.TILLS:
        r = Room('Vt', 3.0, 3.0)
        sets.till(r, (0, -1.5, 0.9), BACK, kind=kind)
        r.new[0].parts = []
        m = sets.Set(r, 'plinth', (0, 0, 0), BACK, 0).mesh
        m.box((-0.6, -2.0, 0.85), (0.6, -1.0, 0.9), sets.WOOD, (175, 152, 128))
        r.new[0].parts = [m.part()]
        till_cells.append((kind + ' (keys side)', _variety_cell(r, (-0.32, -2.35, 1.42), (0, -1.5, 1.1), fov=48, size=(380, 270))))
        till_cells.append((kind + ' (customer side)', _variety_cell(r, (0.35, -0.65, 1.42), (0, -1.5, 1.1), fov=48, size=(380, 270))))
    _variety_sheet('tills', till_cells, cols=4, cw=360, ch=255)


if __name__ == '__main__':
    wanted = [a for a in sys.argv[1:] if not a.startswith('-')]
    if '--variety' in sys.argv:
        check_variety()
        render_variety()
    elif '--sheet' not in sys.argv:
        check_clashes()
        check_vessel()
        check_sill()
        check_collision()
        check_hidden_face()
        check_back_panel()
        check_variety()
        number = 0
        for name, variants in SETS.items():
            for label, v in variants.items():
                number += 1
                if not wanted or name in wanted:
                    run(name, label, number, v)
    if '--variety' not in sys.argv:
        sheet()
