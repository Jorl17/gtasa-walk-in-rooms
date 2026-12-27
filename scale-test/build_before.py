"""Build the package with an older build.py, to compare.   python build_before.py <older build.py> <folder>"""
import os, sys
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'walk-in-rooms', 'kit')
sys.path.insert(0, KIT)
source = open(sys.argv[1], encoding='utf-8').read().replace('os.path.abspath(__file__)', repr(os.path.join(os.path.abspath(KIT), 'build.py')))
sys.argv = ['build.py', sys.argv[2]]
exec(compile(source, 'build_before', 'exec'), {'__name__': '__main__'})
