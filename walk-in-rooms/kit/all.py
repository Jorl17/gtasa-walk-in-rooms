"""Run every place in finished.txt, at the same time when they do not depend on each other, and build the package.   python kit/all.py <mod folder>"""
import ctypes
import glob
import os
import re
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PLACES = os.path.join(HERE, '..', 'places')
FINISHED = [l.strip() for l in open(os.path.join(HERE, '..', 'finished.txt')) if l.strip() and l[0] != '#']
TIME = 1800  # seconds for one place. A slow run is not a failure.
after, files, results, seconds = {}, {}, {}, {}
for path in glob.glob(PLACES + '/*.py'):
    text = open(path, encoding='utf-8').read()
    name = re.search(r"Place\('(\w+)'", text).group(1)
    if name not in FINISHED:
        continue
    files[name] = os.path.basename(path)
    m = re.search(r"after='(\w+)'", text)
    after[name] = m and m.group(1)
assert set(files) == set(FINISHED), 'no file for %s' % (set(FINISHED) - set(files))
assert all(a is None or a in files for a in after.values()), 'a finished place continues with one that is not finished'
done = {n: threading.Event() for n in files}
AT_ONCE = threading.Semaphore(4)  # each place uses several threads, and other runs are going
ONE_BY_ONE = threading.Lock()
FREE, SETTLE = 4e9, 5  # bytes of memory that must be free before the next place starts, and seconds until a new run has taken its own


class Memory(ctypes.Structure):
    """MEMORYSTATUSEX of Windows."""
    _fields_ = [('length', ctypes.c_ulong), ('load', ctypes.c_ulong), ('total', ctypes.c_ulonglong), ('free', ctypes.c_ulonglong)] \
        + [('other%d' % i, ctypes.c_ulonglong) for i in range(5)]


def free_memory():
    memory = Memory(length=ctypes.sizeof(Memory))
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory))
    return memory.free


def wait_for_memory(name):
    """Wait until enough memory is free. One place at a time, with a pause, so that two of them do not count the same free memory."""
    with ONE_BY_ONE:
        time.sleep(SETTLE)
        said = False
        while free_memory() < FREE:
            if not said:
                print('%s waits: %.1f GB of memory are free' % (name, free_memory() / 1e9), file=sys.stderr, flush=True)
                said = True
            time.sleep(SETTLE)


def run(name):
    if after[name]:
        done[after[name]].wait()
    try:
        with AT_ONCE:
            wait_for_memory(name)
            start = time.time()
            r = subprocess.run([sys.executable, files[name]], cwd=PLACES, capture_output=True, text=True, timeout=TIME)
            seconds[name] = time.time() - start
        results[name] = (r.stdout + r.stderr[-600:]).splitlines()
    except subprocess.TimeoutExpired:
        results[name] = ['it did not end within %d minutes' % (TIME / 60)]
    done[name].set()


threads = [threading.Thread(target=run, args=(n,)) for n in files]
[t.start() for t in threads]
[t.join() for t in threads]
good = True
for name in sorted(results):
    passed = 'every check passed' in results[name]
    good &= passed
    print('%s: %s, %.0f s' % (name, 'every check passed' if passed else 'NOT finished', seconds.get(name, TIME)))
    if not passed:
        print('\n'.join('    ' + l[:180] for l in results[name] if not l.startswith('explained'))[:1500])
if good and len(sys.argv) > 1:
    sys.exit(subprocess.run([sys.executable, os.path.join(HERE, 'build.py'), sys.argv[1]]).returncode)
