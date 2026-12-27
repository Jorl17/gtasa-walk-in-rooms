"""The animations of the game: their names, how long they are, and how far they move the body. Only reads the files of the game.
    python ifp.py <game folder> [file ...]          prints every animation of these files (all files without a list)
    python ifp.py <game folder> --check <C file>    checks each {"FILE", "name", ms, moves} of a table in a C file

anim/ped.ifp, and the other .ifp files in anim/anim.img. A file with the same name in modloader/ replaces one of them; we say so."""
import os
import re
import struct
import sys

GAME = sys.argv[1] if len(sys.argv) > 1 else 'C:/Path/To/Game'


def img_files(path):
    """name -> bytes of each file in an archive of version 2."""
    out = {}
    with open(path, 'rb') as f:
        head = f.read(8)
        assert head[:4] == b'VER2', path
        count = struct.unpack('<I', head[4:])[0]
        entries = [struct.unpack('<IHH24s', f.read(32)) for _ in range(count)]
        for offset, streaming, size, name in entries:
            f.seek(offset * 2048)
            out[name.split(b'\0')[0].decode('latin-1').lower()] = f.read((size or streaming) * 2048)
    return out


class Animation:
    def __init__(self, name, seconds, root_start, root_end, root_most):
        self.name, self.seconds = name, seconds
        self.start, self.end, self.most = root_start, root_end, root_most

    @property
    def moves(self):
        """metres that the body ends away from where it started, on the floor"""
        return ((self.end[0] - self.start[0]) ** 2 + (self.end[1] - self.start[1]) ** 2) ** 0.5


def read_ifp(b):
    """name (lower case) -> Animation, for a file of the format ANP3, which all files of San Andreas have."""
    assert b[:4] == b'ANP3', b[:4]
    count = struct.unpack_from('<I', b, 32)[0]
    at, out = 36, {}
    for _ in range(count):
        name = b[at:at + 24].split(b'\0')[0].decode('latin-1')
        objects, size, _ = struct.unpack_from('<III', b, at + 24)
        at += 36
        seconds, start, end, most = 0.0, (0, 0, 0), (0, 0, 0), 0.0
        for o in range(objects):
            bone_name = b[at:at + 24].split(b'\0')[0].decode('latin-1')
            kind, frames, bone = struct.unpack_from('<III', b, at + 24)
            at += 36
            root = kind in (2, 4)  # 3 and 4 in the files of San Andreas: a rotation, or a rotation and a translation
            step = 16 if root else 10
            times = []
            moves = []
            for k in range(frames):
                q = struct.unpack_from('<5h', b, at + k * step)
                times.append(q[4] / 60.0)
                if root:
                    moves.append(tuple(v / 1024.0 for v in struct.unpack_from('<3h', b, at + k * step + 10)))
            at += frames * step
            if times:
                seconds = max(seconds, times[-1])
            if root and moves and (bone == 0 or o == 0):  # the root: where the body is
                start, end = moves[0], moves[-1]
                most = max(((m[0] - start[0]) ** 2 + (m[1] - start[1]) ** 2) ** 0.5 for m in moves)
            del bone_name
        out[name.lower()] = Animation(name, seconds, start, end, most)
    return out


def all_files():
    """file name without .ifp (lower case) -> bytes"""
    out = {k[:-4]: v for k, v in img_files(GAME + '/anim/anim.img').items() if k.endswith('.ifp')}
    out['ped'] = open(GAME + '/anim/ped.ifp', 'rb').read()
    for folder, _, names in os.walk(GAME + '/modloader'):
        for n in names:
            if n.lower().endswith('.ifp') and n.lower()[:-4] in out:
                print('note: modloader replaces %s with %s' % (n, folder))
                out[n.lower()[:-4]] = open(os.path.join(folder, n), 'rb').read()
    return out


def check(c_file):
    """Each line {"FILE", "name", ms, moves} of the C file: the file and the animation exist, the length is within 50 ms, and moves is 1
    exactly when the body ends more than 0.15 m from where it started."""
    files, cache, wrong, count = all_files(), {}, 0, 0
    text = open(c_file).read()
    clips = re.findall(r'\{"(\w+)", "(\w+)", (\d+), ([01])[,}]', text)
    clips += [(f, n, ms, '0') for f, n, ms in re.findall(r'(?:SITTING|STAND)\("(\w+)", "(\w+)", (\d+)\)', text)]
    clips += [({'OFFICE': 'INT_OFFICE', 'FOOD': 'FOOD'}[m], n, ms, '0') for m, n, ms in re.findall(r'\b(OFFICE|FOOD)\("(\w+)", (\d+)\)', text)]
    for file, name, ms, moves in clips:
        count += 1
        f = file.lower()
        if f not in files:
            print('WRONG  %s/%s: no such file' % (file, name)); wrong += 1; continue
        if f not in cache:
            cache[f] = read_ifp(files[f])
        a = cache[f].get(name.lower())
        if not a:
            print('WRONG  %s/%s: no such animation' % (file, name)); wrong += 1; continue
        real_ms, real_moves = round(a.seconds * 1000), int(a.moves > 0.15)
        ok = abs(real_ms - int(ms)) <= 50 and real_moves == int(moves)
        wrong += not ok
        print('%s %s/%s: %d ms (table %s), the body ends %.2f m away, at most %.2f m (table %s)' % ('ok    ' if ok else 'WRONG ', file, name, real_ms, ms, a.moves, a.most, moves))
    print('%d animations, %d wrong' % (count, wrong))
    return wrong


if __name__ == '__main__':
    if len(sys.argv) > 3 and sys.argv[2] == '--check':
        sys.exit(1 if check(sys.argv[3]) else 0)
    files = all_files()
    wanted = [w.lower() for w in sys.argv[2:]] or sorted(files)
    for f in wanted:
        for a in read_ifp(files[f]).values():
            print('%-12s %-24s %6.0f ms  ends %.2f m away, at most %.2f m' % (f.upper(), a.name, a.seconds * 1000, a.moves, a.most))
