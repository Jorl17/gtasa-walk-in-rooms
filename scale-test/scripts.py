"""The WAIT times of the scripts of a package, and the commands between them.   python scripts.py <package>"""
import glob, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'walk-in-rooms', 'kit'))
import script
for path in sorted(glob.glob(sys.argv[1] + '/cleo/*.cs')):
    b = open(path, 'rb').read()
    commands = script.read(b, len(b))
    waits = [a[0][1] for n, a in commands if n == script.WAIT] if hasattr(script, 'WAIT') else [a[0][1] for n, a in commands if n == 1]
    print('%-26s %4d commands, waits %s' % (os.path.basename(path), len(commands), waits[:16]), '| start:', ['%04X' % n for n, _ in commands[:14]])
