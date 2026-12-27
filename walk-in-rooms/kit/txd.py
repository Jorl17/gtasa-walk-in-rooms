"""Read and write texture archives (.txd)."""
import contextlib
import functools
import hashlib
import os
import struct
import threading
import time
import zlib
from collections import OrderedDict

import numpy as np
from PIL import Image

import assets
from assets import chunks, files

NATIVE = 0x15


def textures(b):
    """name -> the unchanged bytes of the chunk of each texture."""
    out = {}
    for kind, s, e, _ in chunks(b, 0, len(b)):
        if kind == 0x16:
            for k, s2, e2, _ in chunks(b, s, e):
                if k == NATIVE:
                    out[b[s2 + 12 + 8:s2 + 12 + 40].split(b'\0')[0].decode('latin1').lower()] = b[s2 - 12:e2]
    return out


def write(entries):
    """An archive with these textures, as a dictionary from textures()."""
    version = 0x1803FFFF
    body = struct.pack('<IIIHH', 1, 4, version, len(entries), 2) + b''.join(entries.values()) + struct.pack('<III', 3, 0, version)
    return struct.pack('<III', 0x16, len(body), version) + body


_encoded = {}


def encode(name, picture):
    """A texture chunk from a PIL image, with all smaller sizes. The sides must be powers of two, up to 1024."""
    key = name, picture.size, picture.mode, hashlib.md5(picture.tobytes()).digest()
    if key not in _encoded:
        _encoded[key] = _encode(name, picture)
    return _encoded[key]


def _encode(name, picture):
    picture = picture.convert('RGBA')
    w, h = picture.size
    assert w & (w - 1) == 0 and h & (h - 1) == 0 and 4 <= min(w, h) and max(w, h) <= 1024, 'the sides must be powers of two, 4 to 1024'
    assert len(name) < 32, 'the name of a texture has at most 31 letters'
    clear = picture.getextrema()[3][0] < 255
    levels = []
    while True:
        levels.append(_compress(np.asarray(picture.resize((max(1, w >> len(levels)), max(1, h >> len(levels))), Image.LANCZOS)), clear))
        if max(w, h) >> len(levels) == 0:
            break
    # Trilinear filter and repeat, Direct3D 9, DXT1 without and DXT3 with transparency.
    head = struct.pack('<II32s32sI4sHHBBBB', 9, 0x1106, name.encode(), b'', 0x8300 if clear else 0x8200, b'DXT3' if clear else b'DXT1', w, h, 16,
                       len(levels), 4, 9 if clear else 8)
    body = head + b''.join(struct.pack('<I', len(l)) + l for l in levels)
    version = 0x1803FFFF
    inner = struct.pack('<III', 1, len(body), version) + body + struct.pack('<III', 3, 0, version)
    return struct.pack('<III', NATIVE, len(inner), version) + inner


def _compress(a, clear):
    h, w = a.shape[:2]
    a = np.pad(a, ((0, -h % 4), (0, -w % 4), (0, 0)), 'edge')
    b = a.reshape(a.shape[0] // 4, 4, a.shape[1] // 4, 4, 4).swapaxes(1, 2).reshape(-1, 16, 4).astype(float)
    rgb = b[..., :3]
    # The two end colours are on the longest direction of the colours in the block.
    middle = rgb.mean(1, keepdims=True)
    d = rgb - middle
    axis = np.linalg.eigh(np.einsum('nij,nik->njk', d, d))[1][:, :, 2]
    along = np.einsum('nij,nj->ni', d, axis)
    ends = np.stack([middle[:, 0] + axis * along.max(1)[:, None], middle[:, 0] + axis * along.min(1)[:, None]], 1).clip(0, 255)
    c = (ends * np.array([31, 63, 31]) / 255 + 0.5).astype(int)
    c = c[..., 0] << 11 | c[..., 1] << 5 | c[..., 2]
    c = np.sort(c, 1)[:, ::-1]
    p = np.stack([(c >> 11) * 255 / 31, (c >> 5 & 63) * 255 / 63, (c & 31) * 255 / 31], -1)
    palette = np.stack([p[:, 0], p[:, 1], (2 * p[:, 0] + p[:, 1]) / 3, (p[:, 0] + 2 * p[:, 1]) / 3], 1)
    index = ((rgb[:, :, None] - palette[:, None]) ** 2).sum(-1).argmin(-1)
    index[c[:, 0] == c[:, 1]] = 0
    colour = np.empty((len(b), 8), np.uint8)
    colour[:, :4] = c.astype('<u2').copy().view(np.uint8).reshape(-1, 4)
    colour[:, 4:] = (index << (2 * np.arange(16))).sum(1).astype('<u4').view(np.uint8).reshape(-1, 4)
    if not clear:
        return colour.tobytes()
    alpha = (b[..., 3] / 17 + 0.5).astype(np.uint8)
    return np.hstack([alpha[:, ::2] | alpha[:, 1::2] << 4, colour]).tobytes()


def _blocks(data, w, h, kind):
    bw, bh = max(1, (w + 3) // 4), max(1, (h + 3) // 4)
    size = 8 if kind == 1 else 16
    raw = np.frombuffer(data, np.uint8, bw * bh * size).reshape(-1, size)
    colour = raw[:, size - 8:]
    c = colour[:, :4].copy().view('<u2').astype(int)
    rgb = np.stack([(c >> 11) * 255 // 31, (c >> 5 & 63) * 255 // 63, (c & 31) * 255 // 31], -1)
    a, d = rgb[:, 0], rgb[:, 1]
    four = (c[:, 0] > c[:, 1]) | (kind != 1)
    p2 = np.where(four[:, None], (2 * a + d) // 3, (a + d) // 2)
    p3 = np.where(four[:, None], (a + 2 * d) // 3, 0)
    palette = np.stack([a, d, p2, p3], 1)
    bits = colour[:, 4:].copy().view('<u4')[:, 0]
    index = (bits[:, None] >> (2 * np.arange(16))) & 3
    out = np.empty((len(raw), 16, 4), np.uint8)
    out[..., :3] = palette[np.arange(len(raw))[:, None], index]
    out[..., 3] = np.where((index == 3) & ~four[:, None], 0, 255)
    if kind == 3:
        x = raw[:, :8]
        out[..., 3] = np.stack([x & 15, x >> 4], -1).reshape(-1, 16) * 17
    elif kind == 5:
        a0, a1 = raw[:, 0].astype(int), raw[:, 1].astype(int)
        steps = np.stack([a0, a1] + [((7 - i) * a0 + i * a1) // 7 for i in range(1, 7)], 1)
        other = np.stack([a0, a1] + [((5 - i) * a0 + i * a1) // 5 for i in range(1, 5)] + [a0 * 0, a0 * 0 + 255], 1)
        steps = np.where((a0 > a1)[:, None], steps, other)
        n = np.zeros(len(raw), np.uint64)
        for i in range(6):
            n |= raw[:, 2 + i].astype(np.uint64) << np.uint64(8 * i)
        which = (n[:, None] >> (np.uint64(3) * np.arange(16, dtype=np.uint64))) & np.uint64(7)
        out[..., 3] = steps[np.arange(len(raw))[:, None], which.astype(int)]
    return out.reshape(bh, bw, 4, 4, 4).swapaxes(1, 2).reshape(bh * 4, bw * 4, 4)[:h, :w]


def decode(entry):
    """A texture chunk as an RGBA image."""
    s = 24
    four = entry[s + 8 + 64 + 4:s + 8 + 64 + 8]
    raster = struct.unpack_from('<I', entry, s + 72)[0]
    w, h, depth = struct.unpack_from('<HHB', entry, s + 80)
    o = s + 88
    if raster & 0x6000:
        n = 256 if raster & 0x2000 else 16
        palette = np.frombuffer(entry, np.uint8, 1024 if n == 256 else 64, o).reshape(-1, 4)
        o += len(palette) * 4 + 4
        return Image.fromarray(palette[np.frombuffer(entry, np.uint8, w * h, o)].reshape(h, w, 4))
    o += 4
    if four[:3] == b'DXT':
        return Image.fromarray(_blocks(entry[o:], w, h, {49: 1, 51: 3, 53: 5}.get(four[3], 5)))
    if depth == 32:
        a = np.frombuffer(entry, np.uint8, 4 * w * h, o).reshape(h, w, 4)[..., [2, 1, 0, 3]].copy()
        if raster & 0xF00 == 0x600:
            a[..., 3] = 255
        return Image.fromarray(a)
    c = np.frombuffer(entry, '<u2', w * h, o).reshape(h, w).astype(int)
    a = np.stack([(c >> 11) * 8, (c >> 5 & 63) * 4, (c & 31) * 8, c * 0 + 255], -1)
    return Image.fromarray(a.astype(np.uint8))


def levels(entry):
    """How many sizes of the picture are in a texture chunk. One size flickers in the distance."""
    return entry[24 + 72 + 4 + 4 + 4 + 1]


@functools.lru_cache(None)
def ready(name, entry):
    """A texture of the game for an archive of ours: with this name, compressed, and with all smaller sizes. The picture stays unchanged
    when it is so already, or when its size is not one that we can write."""
    assert len(name) < 32, 'the name of a texture has at most 31 letters'
    head = 24 + 72
    entry = entry[:32] + name.encode().ljust(32, b'\0') + entry[64:]
    raster, four, w, h = struct.unpack_from('<I4sHH', entry, head)
    if raster & 0x6000 == 0 and four[:3] == b'DXT' and (levels(entry) > 1 or max(w, h) <= 4):
        return entry
    if w & (w - 1) or h & (h - 1) or min(w, h) < 4 or max(w, h) > 1024:
        return entry
    return encode(name, decode(entry))


def find(archive, texture):
    """The chunk of a texture in an archive or in the parents of that archive, or None."""
    while archive:
        if texture.lower() in load(archive):
            return load(archive)[texture.lower()]
        archive = assets.parents().get(archive.lower())
    return None


own = {}  # the archives that places make, by name


def load(archive):
    return own[archive.lower()] if archive.lower() in own else _load(archive)


@functools.lru_cache(400)
def _load(archive):
    name = archive.lower() + '.txd'
    return textures(files().get(name)) if name in files().found else {}


@functools.lru_cache(3000)
def see_through(archive, texture):
    """Whether a texture has transparent pixels. True when we cannot find it."""
    pixels = image(archive, texture) if texture else None
    return bool(texture) if pixels is None else bool((pixels[..., 3] < 250).any())


UNPACKED = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', '_map', 'textures')
SMALL = 128  # pixels. The size that the checks use. Only these are on the disk, because larger ones take much space and few runs need them.
MOST_ON_DISK, MOST_IN_MEMORY = 1e9, 400e6  # bytes
TIDY_EVERY = 1800  # seconds


def _stored(path, size):
    """An unpacked texture that a process has saved, or None. Any process can remove the file at any moment."""
    try:
        with open(path, 'rb') as f:
            pixels = np.frombuffer(bytearray(zlib.decompress(f.read())), np.uint8).reshape(size, size, 4)
        if time.time() - os.path.getmtime(path) > 86400:
            os.utime(path)  # for _tidy(): it was used
        return pixels
    except (OSError, ValueError, zlib.error):
        return None


def _store(path, pixels):
    """Save an unpacked texture for the other processes. When someone else reads or writes the same file at this moment, their copy is as
    good as ours, so we leave it."""
    temporary = '%s.%d.%d' % (path, os.getpid(), threading.get_ident())
    try:
        os.makedirs(UNPACKED, exist_ok=True)
        with open(temporary, 'wb') as f:
            f.write(zlib.compress(pixels.tobytes(), 1))
        os.replace(temporary, path)
        _tidy()
    except OSError:
        with contextlib.suppress(OSError):
            os.remove(temporary)


def _tidy():
    """Remove the saved textures that nobody has used for the longest time when all of them take too much space."""
    last = os.path.join(UNPACKED, 'last_tidy')
    with contextlib.suppress(OSError):
        if time.time() - os.path.getmtime(last) < TIDY_EVERY:
            return
    with open(last, 'w'):
        pass
    found = []
    for f in os.scandir(UNPACKED):
        with contextlib.suppress(OSError):
            found.append((f.stat().st_mtime, f.stat().st_size, f.path))
    total = sum(size for _, size, _ in found)
    for _, size, path in sorted(found):
        if total <= MOST_ON_DISK:
            break
        if path != last:
            with contextlib.suppress(OSError):
                os.remove(path)
                total -= size


class _Pictures:
    """The textures that this process has unpacked, up to MOST_IN_MEMORY. The ones that were not used for the longest time go first."""

    def __init__(self):
        self.kept, self.bytes, self.lock = OrderedDict(), 0, threading.Lock()

    def __call__(self, archive, texture, size=SMALL):
        """A small image for pictures, as an array, or None."""
        key = archive, texture, size
        with self.lock:
            if key in self.kept:
                self.kept.move_to_end(key)
                return self.kept[key]
        pixels = _unpacked(archive, texture, size)
        with self.lock:
            if key not in self.kept:
                self.kept[key] = pixels
                self.bytes += 0 if pixels is None else pixels.nbytes
            while self.bytes > MOST_IN_MEMORY:
                old = self.kept.popitem(last=False)[1]
                self.bytes -= 0 if old is None else old.nbytes
        return pixels

    def cache_clear(self):
        with self.lock:
            self.kept.clear()
            self.bytes = 0


image = _Pictures()


def _unpacked(archive, texture, size):
    entry = None
    while entry is None and archive:
        entry = load(archive).get(texture.lower())
        archive = assets.parents().get(archive.lower())
    if entry is None:
        return None
    # Unpacking takes much longer than reading, so every process keeps its result for the others.
    path = os.path.join(UNPACKED, '%s_%d.z' % (hashlib.md5(entry).hexdigest(), size))
    pixels = _stored(path, size) if size <= SMALL else None
    if pixels is None:
        try:
            pixels = np.array(decode(entry).convert('RGBA').resize((size, size)))
        except (ValueError, struct.error, IndexError):
            return None
        if size <= SMALL:
            _store(path, pixels)
    return pixels
