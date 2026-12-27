"""The model numbers that our models have in the game. build.py gives each model of a place one of the free numbers and changes it everywhere.

A place file has numbers of its own, from 20 that nobody else uses. They are only names for its models. The game has fewer than 5,000 free
numbers, so the package takes only as many as the places use.

../model_numbers.json has the number in the game for each number in a place file. A model keeps its number in every later version. When a
place drops a model, the number stays with the place. A new model gets the number of its place file when that one is free, and otherwise
the next free one.

A line of the table can be changed by hand when a mod starts to use one of our numbers. Saved games do not contain them: the game saves the
model of objects that a script of a mission has created, of pickups, and of buildings that a script has exchanged, and we have none of these.

    python kit/model_numbers.py      how many numbers are used and free"""
import collections
import glob
import json
import os
import re
import struct

import assets
import map_regions
import script

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, '..', 'model_numbers.json')
END = 20000        # the game has room for models below this number. Above are textures, collision and animations.
FIRST = 1000       # below are the numbers of people, weapons, vehicles and special things of the game
DOORS = range(12300, 12320)  # doors.py gives these to the doors that all places share
SECTIONS = ('objs', 'tobj', 'anim', 'hier', 'weap', 'cars', 'peds')
# The arguments of settings of Open San Andreas that are model numbers: section, key -> places in the line, counted from 0.
IN_SETTINGS = {('Map', 'Swap'): (0, 1), ('Map', 'Move'): (0,), ('SwingDoors', 'Door'): (0,), ('LockedDoors', 'Door'): (0,)}
# Commands of scripts with a model -> the place of the argument.
IN_SCRIPTS = {0x0247: 0, 0x0248: 0, 0x0249: 0, 0x0107: 0, 0x029B: 0, 0x0E01: 6}
WHOLE = re.compile(r'(?<![\w.\-])\d+(?![\w.])')


def of_others():
    """Every number that the game or another mod uses."""
    out = {int(q[0]) for _, section, q in assets._lines('*.ide') if section in SECTIONS and q[0].isdigit()}
    for path in glob.glob(assets.GAME + 'data/*.ide'):
        section = None
        for line in open(path, encoding='latin1'):
            line = line.split('#')[0].strip()
            if line and ',' not in line:
                section = line.lower()
            elif line and section in SECTIONS and line.split(',')[0].strip().isdigit():
                out.add(int(line.split(',')[0]))
    return out


def free_numbers(taken):
    """The free numbers, from the longest ranges to the shortest. Other mods rather fill the short gaps between their own numbers."""
    runs = []
    for n in range(FIRST, END):
        if n in taken or n in DOORS:
            continue
        if runs and runs[-1][-1] == n - 1:
            runs[-1].append(n)
        else:
            runs.append([n])
    return [n for run in sorted(runs, key=len, reverse=True) for n in run]


def _own(place):
    """The numbers in the place file that belong to models of this place."""
    return [int(line.split(',')[0]) for line in place['ide'] + ([place['far']['ide']] if place.get('far') else [])]


def load(path=TABLE):
    """name of a place -> {number in the place file: number in the game}"""
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8') as f:
        return {name: {int(a): b for a, b in numbers.items()} for name, numbers in json.load(f).items()}


def store(table, path=TABLE):
    lines = ['  %s: %s' % (json.dumps(name), json.dumps({str(a): b for a, b in sorted(table[name].items())})) for name in sorted(table)]
    text = '{\n%s\n}\n' % ',\n'.join(lines)
    if os.path.exists(path) and open(path, encoding='utf-8').read() == text:
        return
    with open(path + '.new', 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    os.replace(path + '.new', path)


def assign(places, table):
    """Give every model of the places a number. Changes the table."""
    others, given = of_others(), collections.Counter(n for numbers in table.values() for n in numbers.values())
    twice = [n for n, count in given.items() if count > 1]
    assert not twice, 'the table of model numbers has these twice: %s' % twice
    lost = {name: sorted(set(numbers.values()) & others) for name, numbers in table.items() if set(numbers.values()) & others}
    assert not lost, 'the game or a mod now uses numbers of ours. Give these models other ones in model_numbers.json: %s' % lost
    bad = [n for n in given if not FIRST <= n < END or n in DOORS]
    assert not bad, 'these numbers of the table cannot be used: %s' % bad
    free = None
    for p in places:
        same = [n for n, count in collections.Counter(int(line.split(',')[0]) for line in p['ide']).items() if count > 1]
        assert not same, '%s has more than one model with the number %s' % (p['name'], same)
        numbers = table.setdefault(p['name'], {})
        for n in _own(p):
            if n in numbers:
                continue
            if n in others or n in given or not FIRST <= n < END or n in DOORS:
                free = iter(free_numbers(others | set(given))) if free is None else free
                new = next((k for k in free if k not in given), None)
                assert new, 'the game has no free model number left'
            else:
                new = n
            numbers[n] = new
            given[new] += 1


def _in_line(line, at, numbers, what):
    """Change the numbers at some places of a line like 'a, b, c'. A number of ours at another place stops the build, because we would miss it."""
    parts = line.split(',')
    for i, part in enumerate(parts):
        for m in WHOLE.finditer(part):
            if int(m[0]) not in numbers:
                continue
            assert i in at, '%s: %s is the number of a model, and model_numbers.py does not know this kind of line' % (what, m[0])
            parts[i] = part[:m.start()] + str(numbers[int(m[0])]) + part[m.end():]
    return ','.join(parts)


def _in_settings(text, section, numbers, name):
    out = []
    for line in text.split('\n'):
        if line.startswith('['):
            section = re.match(r'\[(\w+)', line)[1]
        elif '=' in line and line[0] != ';':
            key, value = line.split('=', 1)
            line = '%s=%s' % (key, _in_line(value, IN_SETTINGS.get((section, re.sub(r'\d+$', '', key)), ()), numbers, '%s, [%s] %s' % (name, section, key)))
        out.append(line)
    return '\n'.join(out)


def _check(value, numbers, what):
    """Stop when one of our numbers is in a field that translate() does not change."""
    if isinstance(value, dict):
        for k, v in value.items():
            _check(v, numbers, '%s %s' % (what, k))
    elif isinstance(value, (list, tuple)):
        for v in value:
            _check(v, numbers, what)
    elif isinstance(value, int) and not isinstance(value, bool):
        assert value not in numbers, '%s: %d is the number of a model, and model_numbers.py does not know this field' % (what, value)


def translate(place, numbers):
    """A copy of the contents of a place.json with the numbers of the game."""
    p, new = json.loads(json.dumps(place)), lambda n: numbers.get(n, n)
    first = lambda line: _in_line(line, (0,), numbers, p['name'] + ', map file')
    p['ide'], p['ipl'] = [first(line) for line in p['ide']], [first(line) for line in p['ipl']]
    if p.get('far'):
        p['far'].update(ide=first(p['far']['ide']), ipl=first(p['far']['ipl']))
    p['enex'] = _in_settings('\n'.join(p['enex']), 'Map', numbers, p['name']).split('\n') if p['enex'] else []
    p['ini'] = _in_settings(p['ini'], None, numbers, p['name'])
    p['home'] = p.get('home') and [_in_settings(line, 'Home', numbers, p['name']) for line in p['home']]
    for things in [p['things']] + [q['things'] for q in p.get('parts', [])] + [m[2] for m in p.get('missions', [])]:
        for t in things:
            t[0] = new(t[0])
    for m in p.get('music', []):
        if 'model' in m:
            m['model'] = new(m['model'])
        for door in m.get('doors') or []:
            door[0] = new(door[0])
    # Everything else must not have a number of ours.
    known = {'ide', 'ipl', 'far', 'enex', 'ini', 'home', 'things', 'parts', 'missions', 'music'}
    _check({k: v for k, v in place.items() if k not in known}, numbers, p['name'])
    _check([{k: v for k, v in q.items() if k != 'things'} for q in place.get('parts', [])], numbers, p['name'] + ', part')
    _check([m[:2] for m in place.get('missions', [])], numbers, p['name'] + ', missions')
    _check([{k: v for k, v in m.items() if k not in ('model', 'doors')} for m in place.get('music', [])], numbers, p['name'] + ', music')
    return p


def in_script(b, numbers, name):
    """A compiled script with the numbers of the game."""
    commands = script.read(b, len(b))
    changed = False
    for command, arguments in commands:
        for i, (kind, value) in enumerate(arguments):
            if kind in (script.INT16, script.INT32) and value in numbers:
                assert IN_SCRIPTS.get(command & 0x7FFF) == i, '%s: %d is the number of a model, and model_numbers.py does not know command %04X' % (name, value, command)
                arguments[i], changed = (script.INT16, numbers[value]), True
    return script.write(commands) if changed else b


def in_collision(b, numbers):
    """The bytes of a collision file with the models `numbers`: name -> number in the game."""
    out, o = bytearray(b), 0
    while o + 32 <= len(b) and b[o:o + 3] == b'COL':
        name = b[o + 8:o + 30].split(b'\0')[0].decode('latin1').lower()
        if name in numbers:
            struct.pack_into('<H', out, o + 30, numbers[name])
        o += 8 + struct.unpack_from('<I', b, o + 4)[0]
    return bytes(out)


def names(places):
    """name -> number in the game, for the models of translated places."""
    return {line.split(',')[1].strip().lower(): int(line.split(',')[0]) for p in places for line in p['ide'] + ([p['far']['ide']] if p.get('far') else [])}


def prove(target):
    """Read the finished package again. Every model number in it is one of its own .ide file, or one of the game or a mod."""
    read = lambda path: open(target + '/' + path, encoding='latin1').read().split('\n') if os.path.exists(target + '/' + path) else []
    others, own = of_others(), {}
    for line in read('data/maps/ar_rooms.ide'):
        if ',' in line:
            number, name = int(line.split(',')[0]), line.split(',')[1].strip().lower()
            assert number not in own, 'the number %d is in the .ide file twice' % number
            assert number not in others and number < END, 'the number %d of %s belongs to the game or a mod' % (number, name)
            own[number] = name
    used = collections.defaultdict(set)
    section = None
    for line in read('data/maps/ar_rooms.ipl'):
        if ',' not in line:
            section = line.strip()
        elif section == 'inst':
            number, name = int(line.split(',')[0]), line.split(',')[1].strip().lower()
            assert number not in own or own[number] == name, 'the .ipl file has %d for %s, and the .ide file for %s' % (number, name, own[number])
            used['.ipl'].add(number)
    for path in glob.glob(target + '/models/gta3.img/ar_rooms_stream*.ipl'):
        with open(path, 'rb') as f:
            used['streamed map files'].update(number for number, *_ in map_regions.read(f.read()))
    for path in ('OSAAddon.ini', 'AppRecipes.WalkInRooms.ini', 'AppRecipes.RoomLife.ini'):
        for line in read(path):
            if line.startswith('['):
                section = re.match(r'\[([A-Za-z]+)', line)[1]
            elif '=' in line and line[0] != ';':
                key, value = line.split('=', 1)
                key, parts = re.sub(r'\d+$', '', key), value.split(',')
                at = IN_SETTINGS.get((section, key)) if path.startswith('OSA') else (0,) if (section, key) in (
                    ('Room', 'Thing'), ('Missions', 'Door'), ('Music', 'Door'), ('Film', 'Model'), ('Turn', 'Model')) else None
                used[path].update(int(parts[i]) for i in at or ())
    used['AppRecipes.RoomLife.ini'].discard(0)  # an open doorway
    for path in glob.glob(target + '/cleo/*.cs'):
        with open(path, 'rb') as f:
            b = f.read()
        used['scripts'].update(a[IN_SCRIPTS[c & 0x7FFF]][1] for c, a in script.read(b, len(b))
                               if c & 0x7FFF in IN_SCRIPTS and a[IN_SCRIPTS[c & 0x7FFF]][0] in (script.INT8, script.INT16, script.INT32))
    # Below 0 is a model that a script has in its own list.
    unknown = {where: sorted(n for n in numbers if n >= 0 and n not in own and n not in others) for where, numbers in used.items()}
    assert not any(unknown.values()), 'nobody has these model numbers: %s' % {k: v for k, v in unknown.items() if v}
    unplaced = set(own) - set.union(*used.values()) - set(DOORS)
    assert not unplaced, 'these models of ours are nowhere: %s' % sorted(own[n] for n in unplaced)
    with open(target + '/models/coll/ar_rooms.col', 'rb') as f:
        b, o = f.read(), 0
    while o + 32 <= len(b):
        name, number = b[o + 8:o + 30].split(b'\0')[0].decode('latin1').lower(), struct.unpack_from('<H', b, o + 30)[0]
        assert own.get(number) == name, 'the collision of %s has the number %d' % (name, number)
        o += 8 + struct.unpack_from('<I', b, o + 4)[0]
    return len(own)


if __name__ == '__main__':
    table, others = load(), of_others()
    ours = {n for numbers in table.values() for n in numbers.values()}
    print('%d places have %d numbers. %d are free. The game and the other mods have %d.' % (len(table), len(ours), len(free_numbers(others | ours)), len(others)))
