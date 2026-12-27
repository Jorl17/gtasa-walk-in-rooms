"""The people who stand or sit in the places, for the add-on in room-life. A place gives them as [Crowd.] and [Shop.] of Open San
Andreas, which would show the people of every place near CJ at once, in view of the camera. build.py gives them to the add-on instead.
It has one limit for all places, and crowd.c there says who comes first."""
import math
import re

import assets
import cost
import script
from people import ANY, IF, JUMP, NEAR, WAIT, f
from script import number

WALL = 0.3         # metres, the depth of an opening in a place.json without a list of windows
MAY_RUN = (3, 4)   # the local variable that the add-on sets. game.h has the same number.
REACH = 65         # metres. crowd.c has the same number.
MOST = {'guests': 12, 'arrivals': 6, 'openings': 96}  # the add-on takes no more
IS, IS_NOT = 0x0039, 0x8039
PLAY = 0x0812
SOON = 100          # milliseconds between two people, so that they do not move in step
CREATE = {0x009A: (2, 5), 0x0376: (0, 3)}  # command -> the arguments with the point and with the variable for the person
KNOWN = r'Center|Radius|Ped\d+(Anim|Type)?'  # settings of [Crowd.] that the add-on has too. Other crowds stay with Open San Andreas.


# How busy a place is in each hour, with the tables of the mod Proper Ped Density, so that rooms and streets fit together.
TABLES = assets.GAME + 'modloader/proper_ped_density/proper_ped_density.ini'
KINDS = (('NIGHTLIFE', r'Bar(LV)?$|Tavern|Inn$|MistysGarcia|Ballroom|Bowling|Magic|Ball'),
         ('ENTERTAINMENT', r'Diner|Restaurant|Cluckin|Pizza|Doughnut|Donut|Snack|Cinema|DriveIn|SeaLegs|Gannet|Costume|Museum|Wax'),
         ('AIRPORT', r'Airport|Linden|Tram|Ferry'), ('BUSINESS', r'Police|Sheriff|Loan|Hospital|Clinic|Motel|Hotel|School'), ('SHOPPING', r''))
STAFF = re.compile(r'BARman|Barserve|cashier|SHP_Serve|Type_Loop|wash_up|Copbrowse_loop', re.I)  # what people do who work there
POLICE = '6'          # the type of a person
# Work clothes of one chain or one job -> the places where they fit. Whoever wears them works there and never leaves as a visitor.
UNIFORMS = {'155': r'Pizza', '167': r'Cluckin', '205': r'Burger', '217': r'Cloth|TVTower|DoubleFeature', '16': r'Airport'}
WORK_CLOTHES = {'27', '50', '61', '70', '71', '168', '171', '172', '209', '260', *UNIFORMS}
LONELY = 250          # metres to the next place of ours with people


def _is_staff(line):
    q = [v.strip() for v in line.split(',')]
    return q[2] == '1' or q[1] == POLICE or q[0] in WORK_CLOTHES or len(q) > 8 and bool(STAFF.search(q[8]))


def tables():
    """The [General] lines with a number for each hour: first a working day, then the weekend."""
    text = open(TABLES, encoding='latin1').read()
    out = []
    for i, (kind, _) in enumerate(KINDS):
        for j, day in enumerate(('Hours', 'HoursWeekend')):
            hours = re.search(r'(?m)^%s_%s=(.*?)\s*$' % (day, kind), text)[1].split(',')
            assert len(hours) == 24, kind
            out.append('Busy%d=%s' % (2 * i + j + 1, ','.join('%.2f' % float(h) for h in hours)))
    return '\n'.join(out) + '\n'


def _types():
    """Model number of a person -> his type in the game: 4 for a man, 5 for a woman."""
    lines = (line.split(',') for line in open(assets.GAME + 'data/peds.ide', encoding='latin1'))
    return {int(q[0]): 5 if q[3].strip() in ('CIVFEMALE', 'PROSTITUTE') else 4 for q in lines if len(q) > 5 and q[0].strip().isdigit()}


def _guests(place, types):
    """Take the people out of the settings of a place, and return their lines for the add-on."""
    lines, sections = [], re.split(r'(?m)^(?=\[)', place['ini'])
    for i, section in enumerate(sections):
        values = dict(re.findall(r'(?m)^(\w+)=(.*?)\s*$', section))
        if section.startswith('[Crowd.') and all(re.fullmatch(KNOWN, key) for key in values):
            for n in sorted(int(key[3:]) for key in values if re.fullmatch(r'Ped\d+', key)):
                model, *where = [v.strip() for v in values['Ped%d' % n].split(',')]
                animation = values.get('Ped%dAnim' % n)
                lines.append(', '.join([model, values.get('Ped%dType' % n) or str(types[int(model)]), '0', *where] + ([animation] if animation else [])))
            sections[i] = ''
        elif section.startswith('[Shop.') and 'Clerk' in values:
            model, *where = [v.strip() for v in values['Clerk'].split(',')]
            lines.insert(0, ', '.join([model, str(types[int(model)]), '1', *where]))
            sections[i] = re.sub(r'(?m)^Clerk=.*\n?', '', section)
    place['ini'] = ''.join(sections)
    return lines


def _shop(place):
    """Take the exits out of [Shop.], and return the lines about the shop for the add-on. Without exits, Open San Andreas takes only
    passers-by as customers, and never creates somebody before the eyes of CJ. They still leave through the door. The add-on brings a
    passer-by to one of these points when nobody is there, while the camera does not see it."""
    lines = []
    for section in re.findall(r'(?m)^\[Shop\.\w+\]\n(?:(?!\[).*\n?)*', place['ini']):
        assert not lines, place['name'] + ' has two shops, and the add-on takes one'
        values = dict(re.findall(r'(?m)^(\w+)=(.*?)\s*$', section))
        exits = [values[key] for key in sorted(values) if re.fullmatch(r'Exit\d+', key)]
        lines = ['Shop=%s, %s, %s' % (','.join(values['Center'].split(',')[:2]), values['Node' + values['Outside']], values.get('PickRadius', '35'))]
        lines += ['Arrival%d=%s' % (i + 1, point) for i, point in enumerate(exits)]
        place['ini'] = place['ini'].replace(section, re.sub(r'(?m)^Exit\d+=.*\n?', '', section))
    return lines


def _sellers(place):
    """Open San Andreas shows and removes the sellers of its shops at this distance, also in a place that was saved with another number."""
    place['ini'] = re.sub(r'(?m)^PreviewRadius=.*$', '%s=%g' % cost.RADIUS['Zone'], place['ini'])


def _windows(place):
    """All doors and windows, from visible.windows(). The list `openings` only says from which sides the room is drawn."""
    return place.get('windows') or [[*o[:5], WALL] for o in place['openings']]


def ask_add_on(commands):
    """Change a script of people.walk_in, so that it has its people only while the add-on allows it."""
    assert not any(q == MAY_RUN for _, a in commands for q in a), 'the script uses the variable of the add-on'
    allowed, forbidden = [IS, [MAY_RUN, number(1)]], [IS_NOT, [MAY_RUN, number(1)]]
    # From the end to the start, so that the numbers of the lines before stay right. First the wait after the people are gone.
    last = max(i for i, (n, _) in enumerate(commands) if n == NEAR and commands[i - 1][0] == WAIT)
    commands = script.replace(commands, last, last + 1, [[IF, [number(1)]], commands[last], allowed])
    leave = next(i for i, (n, _) in enumerate(commands) if n == 0x8000 | NEAR)
    start = max(i for i in range(leave) if commands[i][0] == IF)
    count = commands[start][1][0][1]
    assert ANY < count < ANY + 7, 'the script leaves for another reason than we know'
    commands = script.replace(commands, start, start + 1, [[IF, [number(count + 1)]], forbidden])
    begin = next(i for i, (n, _) in enumerate(commands) if n == NEAR)
    assert commands[begin - 4] == [IF, [number(3)]] and commands[begin + 1][0] == JUMP
    near = [NEAR, commands[begin][1][:-1] + [f(REACH)]]
    commands = script.replace(commands, begin - 4, begin + 1, [[IF, [number(4)]], *commands[begin - 3:begin], near, allowed])
    # The add-on allows it at a moment when the camera does not see the room, so the people must be there quickly.
    assert commands[2][0] == WAIT
    for i, (n, a) in enumerate(commands):
        if n == WAIT and (i == 2 or commands[i - 1][0] == PLAY and a[0][1] > SOON):
            commands[i] = [WAIT, [number(SOON)]]
    return commands


def _is_asked(commands):
    return any(n in CREATE for n, _ in commands)


def own_script(path):
    """The compiled script for the package. A script that creates people asks the add-on first."""
    b = open(path, 'rb').read()
    commands = script.read(b, len(b))
    return script.write(ask_add_on(commands)) if _is_asked(commands) else b


def _script_lines(path):
    b = open(path, 'rb').read()
    commands = script.read(b, len(b))
    if not _is_asked(commands):
        return []
    created = [(a[CREATE[n][0]:][:3], a[CREATE[n][1]]) for n, a in commands if n in CREATE]
    spots = sorted({tuple(round(q[1], 2) for q in point) for point, _ in created})
    name = next(a[0][1] for n, a in commands if n == 0x03A4).decode()
    return ['Script=%s, %d' % (name, len({who for _, who in created}))] + ['ScriptSpot%d=%.2f, %.2f, %.2f' % (i + 1, *q) for i, q in enumerate(spots)]


def settings(places, scripts):
    """The sections of AppRecipes.RoomLife.ini. places: the contents of the place.json files. Their people leave the settings for Open San
    Andreas. scripts: name of a place -> its compiled scripts."""
    out, types = [], _types()
    middle = {p['name']: p['space'][:2] for p in places}
    for p in places:
        _sellers(p)
        windows = _windows(p)
        guests = sorted(_guests(p, types), key=lambda line: not _is_staff(line)) if windows else []
        lines = ['Guest%d=%s' % (i + 1, line) for i, line in enumerate(guests)]
        for line in guests + (p.get('home') or []):
            model = line.split('=')[-1].split(',')[0].strip()
            if model in UNIFORMS and (line in guests or line.startswith('Person')):
                assert re.search(UNIFORMS[model], p['name']), '%s: model %s wears the clothes of another chain' % (p['name'], model)
        if guests:
            kind = next(i for i, (_, names) in enumerate(KINDS) if re.search(names, p['name']))
            near = [n for n, (x, y) in middle.items() if n != p['name'] and math.hypot(x - middle[p['name']][0], y - middle[p['name']][1]) < LONELY]
            lines += ['Busy=%d' % (kind + 1), 'Staff=%d' % sum(map(_is_staff, guests))] + ([] if near else ['Lonely=1'])
        own = [line for path in scripts[p['name']] for line in _script_lines(path)]
        own += _shop(p) if windows else []
        own += ['Sellers=%d, %.2f, %.2f' % (count, x, y) for name, x, y, _, count in cost.circles(p['ini']) if name.endswith('sellers')]
        if not lines and not own and not p.get('home'):
            continue
        assert sum(line.startswith('Script=') for line in own) < 2, p['name'] + ' has two scripts with people, and the add-on takes one'
        for what, count in (('guests', len(guests)), ('openings', len(windows)), ('arrivals', sum(line.startswith('Arrival') for line in own)), ('guests', sum(line.startswith('ScriptSpot') for line in own))):
            assert count <= MOST[what], '%s has %d %s, and the add-on takes %d' % (p['name'], count, what, MOST[what])
        out.append('[Place%d]\nName=%s\nRoom=%s\n%s\n\n' % (len(out) + 1, p['name'], ', '.join('%.2f' % v for v in p['space']), '\n'.join(
            ['Opening%d=%.2f, %.2f, %.3f, %.3f, %.2f, %.2f' % (i + 1, *o) for i, o in enumerate(windows)] + lines + own)))
    return ''.join(out)
