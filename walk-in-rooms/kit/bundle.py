"""Put the models and textures of a package into one archive of the game.   python kit/bundle.py <package folder>

Mod Loader opens a loose file each time the game needs it, on the thread of the game. With one archive, the file stays open. Files with the
name of a file of the original game replace it, and Mod Loader does that only for loose files, so they stay loose. Run it after verify.py,
which reads the loose files."""
import os
import struct
import sys

import assets

BLOCK = 2048
ARCHIVE, LINE = 'ar_rooms.img', 'IMG MODELS\\AR_ROOMS.IMG\n'
MOST_LETTERS = 23


def names(path):
    """name -> (first block, blocks) of an archive of the game."""
    with open(path, 'rb') as f:
        assert f.read(4) == b'VER2', path
        count = struct.unpack('<I', f.read(4))[0]
        table = f.read(32 * count)
    found = {}
    for i in range(count):
        first, blocks, _, name = struct.unpack_from('<IHH24s', table, 32 * i)
        found[name.split(b'\0')[0].decode('latin1').lower()] = first, blocks
    return found


def bundle(package):
    folder, archive, loader = package + '/models/gta3.img', '%s/models/%s' % (package, ARCHIVE), package + '/ar_rooms.txt'
    assert not os.path.exists(archive), 'this package is bundled already'
    original = {n for a in ('gta3.img', 'gta_int.img') for n in names(assets.GAME + 'models/' + a)}
    ours = sorted(n for n in os.listdir(folder) if n.lower() not in original and n.lower().endswith(('.dff', '.txd')))
    assert ours and all(len(n) <= MOST_LETTERS for n in ours)
    table, at = [], -(-(8 + 32 * len(ours)) // BLOCK)
    with open(archive + '.new', 'wb') as out:
        for n in ours:
            with open(os.path.join(folder, n), 'rb') as f:
                data = f.read()
            blocks = -(-len(data) // BLOCK)
            assert 0 < blocks < 65536, n
            out.seek(at * BLOCK)
            out.write(data.ljust(blocks * BLOCK, b'\0'))
            table.append(struct.pack('<IHH24s', at, blocks, 0, n.encode('latin1')))
            at += blocks
        out.seek(0)
        out.write(b'VER2' + struct.pack('<I', len(ours)) + b''.join(table))
    os.replace(archive + '.new', archive)
    check(folder, archive, ours)
    for n in ours:
        os.remove(os.path.join(folder, n))
    with open(loader) as f:
        lines = f.read()
    with open(loader, 'w', newline='\n') as f:
        f.write(LINE + lines)
    print('%d files in %s, %d MB. %d stay loose' % (len(ours), ARCHIVE, os.path.getsize(archive) >> 20, len(os.listdir(folder))))


def check(folder, archive, ours):
    """Every file comes out of the archive as it went in."""
    found = names(archive)
    assert set(found) == {n.lower() for n in ours} and len(found) == len(ours)
    with open(archive, 'rb') as f:
        for n in ours:
            first, blocks = found[n.lower()]
            f.seek(first * BLOCK)
            got = f.read(blocks * BLOCK)
            with open(os.path.join(folder, n), 'rb') as g:
                data = g.read()
            assert got[:len(data)] == data and not any(got[len(data):]), n


if __name__ == '__main__':
    bundle(sys.argv[1].rstrip('/\\'))
