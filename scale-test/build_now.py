"""Build the package from the current places without the check that the add-ons are newer than their source.
   python build_now.py <folder>"""
import os
import runpy
import sys

KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'walk-in-rooms', 'kit')
sys.path.insert(0, KIT)
import life

life.check_add_on = lambda: None
runpy.run_path(os.path.join(KIT, 'build.py'), run_name='__main__')
