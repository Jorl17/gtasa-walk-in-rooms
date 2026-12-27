"""Take a compiled CLEO script apart into commands, change it, and put it together again.

A command is [number, [arguments]]. An argument is (type, value). A jump target is ('label', index of a command)."""
import struct

INT8, INT16, INT32, FLOAT = 4, 5, 1, 6
END = 0  # after the last argument of a command that takes any number of them
COUNTS = {
    0x0000: 0, 0x0001: 1, 0x0002: 1, 0x0004: 2, 0x0005: 2, 0x0006: 2, 0x0007: 2, 0x000A: 2, 0x000B: 2, 0x000E: 2, 0x0018: 2, 0x0019: 2, 0x001A: 2, 0x001B: 2,
    0x0020: 2, 0x0021: 2, 0x0022: 2, 0x0023: 2, 0x0028: 2, 0x0029: 2, 0x0038: 2, 0x0039: 2, 0x003B: 2, 0x004D: 1, 0x0050: 1, 0x0051: 0, 0x0084: 2, 0x0085: 2, 0x009A: 6,
    0x00A0: 4, 0x00D6: 1, 0x00EC: 6, 0x00F0: 6, 0x0109: 2, 0x010A: 2, 0x010E: 2, 0x0118: 1, 0x0172: 2, 0x0173: 2, 0x0177: 2, 0x01C2: 1, 0x01C4: 1,
    0x0209: 3, 0x0215: 1, 0x02E1: 6, 0x032B: 7, 0x0223: 2, 0x0226: 2, 0x0247: 1, 0x0248: 1, 0x0249: 1, 0x0256: 1, 0x0376: 4, 0x038B: 0, 0x03A4: 1, 0x03CA: 1, 0x0457: 2, 0x04ED: 1, 0x04EE: 1,
    0x04EF: 1, 0x051A: 2, 0x056D: 1, 0x05F6: 7, 0x0605: 9, 0x0611: 2, 0x0613: 3, 0x0615: 1, 0x0616: 1, 0x0618: 2, 0x061B: 1, 0x077E: 1, 0x07F7: 2, 0x080E: 2, 0x0812: 9,
    0x008B: 2, 0x0860: 2, 0x0A93: 0, 0x0AAA: 2, 0x0AF0: 4, 0x0E01: 7, 0x0E24: 4, 0x0E2E: 10, 0x0E2F: 1, 0x0E30: 4, 0x0E31: 2, 0x0E37: 4, 0x0E40: 1, 0x0E83: 2, 0x0E89: 2,
    0x0EA7: 3, 0x0EE4: 3, 0x0EEA: 5, 0x0EFF: 3, 0x0F02: 10,
    0x0AA5: 10,  # call a function: address, number of arguments, bytes to take from the stack, six arguments from last to first, END
}
JUMPS = (0x0002, 0x004D, 0x0050)


def read(b, end=None):
    """The commands of a script. The part after the code, with its source text, is left out."""
    end = b.find(b'{$') if end is None else end
    o, places, out = 0, {}, []
    while o < end:
        number = struct.unpack_from('<H', b, o)[0]
        if number & 0x7FFF not in COUNTS:
            if out and out[-1][0] in (0x0A93, 0x0051):
                break  # the code has ended
            raise ValueError('unknown command %04X at %d, after %s' % (number, o, out[-3:]))
        places[o] = len(out)
        o += 2
        arguments = []
        for _ in range(COUNTS[number & 0x7FFF]):
            t = b[o]
            if t == INT8: v, n = struct.unpack_from('<b', b, o + 1)[0], 1
            elif t == INT16: v, n = struct.unpack_from('<h', b, o + 1)[0], 2
            elif t == INT32: v, n = struct.unpack_from('<i', b, o + 1)[0], 4
            elif t == FLOAT: v, n = struct.unpack_from('<f', b, o + 1)[0], 4
            elif t == END: v, n = b'', 0
            elif t in (2, 3): v, n = struct.unpack_from('<H', b, o + 1)[0], 2
            elif t in (7, 8): v, n = b[o + 1:o + 7], 6
            elif t == 9: v, n = b[o + 1:o + 9], 8
            elif t == 0xE: v, n = b[o + 2:o + 2 + b[o + 1]], 1 + b[o + 1]
            else: raise ValueError('unknown argument type %d at %d, in %04X after %s' % (t, o, number, out[-2:]))
            arguments.append((t, v))
            o += 1 + n
        out.append([number, arguments])
    for number, arguments in out:
        if number in JUMPS:
            arguments[0] = ('label', places[-arguments[0][1]])
    return out


def _bytes(a):
    t, v = a
    if t == 'label': return struct.pack('<Bi', INT32, 0)
    if t == INT8: return struct.pack('<Bb', t, v)
    if t == INT16: return struct.pack('<Bh', t, v)
    if t == INT32: return struct.pack('<Bi', t, v)
    if t == FLOAT: return struct.pack('<Bf', t, v)
    if t in (2, 3): return struct.pack('<BH', t, v)
    if t == 0xE: return struct.pack('<BB', t, len(v)) + v
    return bytes([t]) + v


def write(commands):
    places, o = [], 0
    for number, arguments in commands:
        places.append(o)
        o += 2 + sum(len(_bytes(a)) for a in arguments)
    places.append(o)
    out = b''
    for number, arguments in commands:
        out += struct.pack('<H', number)
        for a in arguments:
            out += struct.pack('<Bi', INT32, -places[a[1]]) if a[0] == 'label' else _bytes(a)
    return out


def replace(commands, first, last, new, jump_over=False):
    """Put new commands in the place of commands[first:last]. In `new`, ('label', i) is a command of the old list and ('here', n) is new[n].
    Jumps to a removed command go to the first new one. Jumps to commands[first] do so too when nothing is removed, or pass the new
    commands with jump_over."""
    move = len(new) - (last - first)

    def at(i):
        if i < first or i == first and not jump_over:
            return i
        return first if first < i < last else i + move
    fix = lambda a: ('label', first + a[1]) if a[0] == 'here' else ('label', at(a[1])) if a[0] == 'label' else a
    return [[n, [fix(a) for a in args]] for n, args in commands[:first] + new + commands[last:]]


def number(v):
    if isinstance(v, float): return FLOAT, v
    return (INT8 if -128 <= v < 128 else INT16 if -32768 <= v < 32768 else INT32), v


def text(c):
    n, a = c
    return '%04X %s' % (n, ' '.join('>%d' % v if t == 'label' else '$%d' % v if t == 2 else '%d@' % v if t == 3 else '%.4f' % v if t == FLOAT else repr(v) for t, v in a))
