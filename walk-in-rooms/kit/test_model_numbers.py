"""Tests of model_numbers.py.   python kit/test_model_numbers.py [empty folder]

With a folder, we also build the package twice: with the numbers of the place files, and with another number for every model. Then we compare
all files of both. This comparison knows nothing about the kinds of lines that model_numbers.py changes."""
import collections
import filecmp
import glob
import json
import os
import re
import struct
import subprocess
import sys

import doors
import model_numbers
import script

HERE = os.path.dirname(os.path.abspath(__file__))
WORD = re.compile(r'[-+]?\d+\.\d+|[-+]?\d+|[A-Za-z_]+|\S')
failed = []


def check(ok, what):
    print('ok    ' if ok else 'FAILED', what)
    failed.extend([] if ok else [what])


def stops(function, *arguments):
    try:
        function(*arguments)
    except AssertionError as e:
        return str(e) or 'yes'
    return ''


def place(name, first, count=3, **more):
    ids = range(first, first + count)
    return dict({'name': name, 'ide': ['%d, ar_%s%d, ar_%s, 100, 0' % (n, name, n - first, name) for n in ids],
                 'ipl': ['%d, ar_%s%d, 0, 1.0, 2.0, 3.0, 0, 0, 0, 1, -1' % (n, name, n - first) for n in ids], 'enex': [], 'ini': '', 'things': [[n, 1.0, 2.0, 3.0, 1] for n in ids],
                 'space': [float(first), 1.0]}, **more)


def small_cases():
    others = model_numbers.of_others()
    free = model_numbers.free_numbers(others)
    a, b = free[0], free[400]
    table = {}
    model_numbers.assign([place('a', a), place('b', b)], table)
    check(table == {'a': {a + i: a + i for i in range(3)}, 'b': {b + i: b + i for i in range(3)}}, 'a free number of a place file stays')
    before = json.dumps(table)
    model_numbers.assign([place('c', a), place('d', 100000)], table)
    c, d = [list(table[n].values()) for n in 'cd']
    check(json.dumps({k: table[k] for k in 'ab'}) == before and len(set(c + d) | set(table['a'].values()) | set(table['b'].values())) == 12,
          'two places with the same numbers, or with numbers above 20000, get others, and the first ones keep theirs')
    model_numbers.assign([place('a', a, 2), place('e', a + 1)], table)
    check(table['a'][a + 2] == a + 2 and a + 2 not in table['e'].values(), 'the number of a model that a place has dropped is not given away')
    check(all(n not in others and model_numbers.FIRST <= n < model_numbers.END and n not in model_numbers.DOORS for t in table.values() for n in t.values()), 'nobody gets a number of the game, of a mod or of our doors')
    check('now uses' in stops(model_numbers.assign, [], {'a': {5000: min(n for n in others if n > 5000)}}), 'a number that a mod has now stops the build')
    check('twice' in stops(model_numbers.assign, [], {'a': {5000: a}, 'b': {5000: a}}), 'and a number that is in the table twice')
    check(max(doors.NUMBERS.values()) in model_numbers.DOORS, 'the numbers of our doors are kept free')

    numbers = {12101: 19001, 12102: 19002}
    p = place('x', 12101, 2, enex=['Enex=AMMUN3, 12101.5, 2, -100', 'Swap=1522, 12101, 1.0, 2.0, 3.0'], ini='[SwingDoors.x]\nDoor1=12102, 1.0,2.0,3.0, -90,90\n; 12101\n[Shop.x]\nMax=3',
              missions=[[['GENOTB', 1.0, 2.0, 3.0], 'CAT4', [[12102, 1.0, 2.0, 3.0]]]], parts=[{'space': [1.0], 'views': [], 'things': [[12101, 1.0, 2.0, 3.0, 2]]}],
              music=[{'thing': 'radio', 'doors': [[12101, 1.0, 2.0, 3.0, 90.0], [0, 1.0, 2.0, 3.0, 0.0]]}, {'model': 12102, 'at': [1.0]}])
    q = model_numbers.translate(p, numbers)
    text = json.dumps(q).replace('; 12101', '').replace('12101.5', '').replace('12101.0', '')
    check('12101' not in text and '12102' not in text and q['enex'] == ['Enex=AMMUN3, 12101.5, 2, -100', 'Swap=1522, 19001, 1.0, 2.0, 3.0'], 'every field is changed, and coordinates stay')
    check(p == json.loads(json.dumps(p)) and p['things'][0][0] == 12101, 'the original stays')
    check('does not know' in stops(model_numbers.translate, dict(p, ini='[Zone.x]\nPreview1=12101, 1,2,3'), numbers), 'a number in an unknown kind of line stops the build')
    check('does not know' in stops(model_numbers.translate, dict(p, ini='[SwingDoors.x]\nDoor1=1500, 1,2,3, 12102'), numbers), 'also at an unknown place of a known line')
    check('does not know' in stops(model_numbers.translate, dict(p, cameras=[[12101, 1.0]]), numbers), 'and in an unknown field')
    code = script.write([[0x0247, [(script.INT16, 12101)]], [0x0247, [(script.INT16, 1234)]], [0x0093, []]][:2])
    changed = script.read(model_numbers.in_script(code, numbers, 'x'), len(code))
    check([a[0][1] for _, a in changed] == [19001, 1234], 'a model in a script')
    check('does not know' in stops(model_numbers.in_script, script.write([[0x0109, [(2, 8), (script.INT16, 12101)]]]), numbers, 'x'), 'an unknown command with the number stops the build')


def words(path):
    """Every line of a text file as words, so that a number is one word."""
    with open(path, encoding='latin1') as f:
        return [WORD.findall(line) for line in f]


def compare(a, b, new):
    """The files of two packages. new: number in a -> number in b. Return (problems, how often each kind of file has a number of ours)."""
    problems, count = [], collections.Counter()

    def pair(x, y, where, whole=True):
        if x == y:
            if whole and x in new:
                problems.append('%s: %s is the same in both' % (where, x))
        elif x not in new or new[x] != y:
            problems.append('%s: %s became %s' % (where, x, y))
        else:
            count[os.path.splitext(where.split(' ')[0])[1]] += 1
    names = [{os.path.relpath(f, d).replace('\\', '/') for f in glob.glob(d + '/**/*', recursive=True) if os.path.isfile(f)} for d in (a, b)]
    if names[0] != names[1]:
        return ['other files: %s' % sorted(names[0] ^ names[1])[:5]], count
    for name in sorted(names[0]):
        x, y = a + '/' + name, b + '/' + name
        if name.endswith(('.ini', '.ide', '.ipl', '.txt', '.dat')):
            lines = words(x), words(y)
            if [len(q) for q in lines[0]] != [len(q) for q in lines[1]]:
                problems.append(name + ': the lines have other words')
                continue
            for n, (p, q) in enumerate(zip(*lines)):
                for i, (v, w) in enumerate(zip(p, q)):
                    if v.isdigit() and w.isdigit() and (int(v) in new or v != w):
                        pair(int(v), int(w), '%s line %d' % (name, n + 1))
                    elif v != w:
                        problems.append('%s line %d: %s became %s' % (name, n + 1, v, w))
        elif name.endswith('.cs'):
            code = [script.read(d, len(d)) for d in (open(x, 'rb').read(), open(y, 'rb').read())]
            for (c, p), (d, q) in zip(*code):
                for v, w in zip(p, q):
                    if c != d or v[0] != w[0]:
                        problems.append(name + ': another command')
                    elif v[0] in (script.INT16, script.INT32) and (v[1] in new or v != w):
                        pair(v[1], w[1], name)
        elif name == 'models/coll/ar_rooms.col':
            p, q, o = open(x, 'rb').read(), open(y, 'rb').read(), 0
            while o < len(p):
                size = 8 + struct.unpack_from('<I', p, o + 4)[0]
                if p[o:o + 30] + p[o + 32:o + size] != q[o:o + 30] + q[o + 32:o + size]:
                    problems.append('%s: more than a number is different at %d' % (name, o))
                here = [struct.unpack_from('<H', d, o + 30)[0] for d in (p, q)]
                if here[0] in new or here[0] != here[1]:
                    pair(*here, name)
                o += size
        elif not filecmp.cmp(x, y, shallow=False):
            problems.append(name + ' is different')
    return problems, count


def sources():
    """What the package is made from, to see whether somebody changes it during the test."""
    with open(HERE + '/../finished.txt') as f:
        finished = [line.strip() for line in f if line.strip() and line[0] != '#']
    paths = [p for n in finished for p in glob.glob('%s/../out/%s/*.*' % (HERE, n)) if p.endswith(('.json', '.dff', '.col', '.txd', '.cs'))] + glob.glob(HERE + '/*.py')
    return finished, {p: os.path.getmtime(p) for p in paths}


def whole_package(folder):
    for _ in range(5):
        before = sources()
        problems = both_packages(folder)
        if sources() == before:
            break
        print('        somebody has changed a place during the test, so we start again')
    for ok, what in problems:
        check(ok, what)


def both_packages(folder):
    results = []
    check = lambda ok, what: results.append((ok, what))
    for name in ('a.json', 'b.json'):
        if os.path.exists(folder + '/' + name):
            os.remove(folder + '/' + name)
    build = lambda name: subprocess.run([sys.executable, HERE + '/build.py', '%s/%s' % (folder, name), '%s/%s.json' % (folder, name)], capture_output=True, text=True, timeout=600)
    # First every place has the numbers of its file, also when they are not free any more in the table of the finished package.
    r = build('a')
    check(r.returncode == 0, 'the package with the first table ' + r.stderr[-300:])
    table = model_numbers.load(folder + '/a.json')
    first = {n for numbers in table.values() for n in numbers.values()}
    free = [n for n in model_numbers.free_numbers(model_numbers.of_others()) if n not in first]
    new = dict(zip(sorted(first), reversed(free)))
    assert len(new) == len(first), 'there are not enough free numbers for this test'
    model_numbers.store({name: {k: new[v] for k, v in numbers.items()} for name, numbers in table.items()}, folder + '/b.json')
    r = build('b')
    check(r.returncode == 0, 'the package with another number for every model ' + r.stderr[-300:])
    problems, count = compare(folder + '/a', folder + '/b', new)
    print('\n'.join(problems[:12]))
    print('       ', len(table), 'places,', len(new), 'numbers. Changed:', dict(count))
    check(not problems, 'only the numbers are different, and none stays')
    problems, _ = compare(folder + '/a', folder + '/a', new)
    check(len(problems) >= 3 * len(new), 'the comparison finds numbers that stay')
    # The numbers in each place, from the settings of the room add-on.
    rooms = [re.split(r'(?m)^; (\w+)\n', open('%s/%s/AppRecipes.WalkInRooms.ini' % (folder, d), encoding='latin1').read()) for d in 'ab']
    good = 0
    things = lambda text: [int(n) for n in re.findall(r'(?m)^Thing=(\d+)', text)]
    for i in range(1, len(rooms[0]), 2):
        # The parts of all places come after the last room, as sections of their own.
        name, (x, y) = rooms[0][i], [things('[Room'.join(r[i + 1].split('[Room')[:2])) for r in rooms]
        good += rooms[1][i] == name and [new.get(n, n) for n in x] == y and set(x) & set(new) <= set(table[name].values())
    check(good == len(table), 'in each of %d places, the things have the numbers of that place' % good)
    parts = [[things(t) for t in r[-1].split('[Room')[2:]] for r in rooms]
    owners = [{name for name, numbers in table.items() if set(p) & set(numbers.values())} for p in parts[0]]
    check([[new.get(n, n) for n in p] for p in parts[0]] == parts[1] and all(len(o) < 2 for o in owners), 'and so do those of the %d parts' % len(owners))
    return results


if __name__ == '__main__':
    small_cases()
    if len(sys.argv) > 1:
        whole_package(sys.argv[1].replace('\\', '/').rstrip('/'))
    print('%d failed' % len(failed))
    sys.exit(bool(failed))
