# Tools for measuring many places

With these files I measure how much time and space the walk-in rooms need with up to 1,000 places, without starting the game. You need them only when you want to change the add-ons or the kit. To play, see the [main readme](../README.md).

Most [Python](https://www.python.org) scripts need the environment variable `SA_GAME` with the folder of the game, and [Python 3](https://www.python.org) with [NumPy](https://github.com/numpy/numpy). The top of most files contains the command line. Run `ids.py` and `zones.py` from this folder. `zones.py` also needs the built places in `walk-in-rooms/out`.

| File | What it does |
|---|---|
| `synth.py` | writes the settings of a package with any number of places, as copies of the finished ones |
| `bench_rooms.c` | measures the add-on of the rooms in each frame, with the settings from `synth.py` |
| `bench_life.c` | measures [Room Life](https://github.com/Jorl17/gtasa-walk-in-rooms/tree/main/room-life): reading the settings, and each frame when CJ is far from every place |
| `crowd.sh` | walks CJ through Angel Pine with the test of [Room Life](https://github.com/Jorl17/gtasa-walk-in-rooms/tree/main/room-life), to compare two versions |
| `osa_copy.py`, `osa_reading.c`, `osa.sh` | measure how long [Open San Andreas](https://libertycity.net/files/gta-san-andreas/97979-open-san-andreas-interiors-in-the-style.html) takes to read its settings, and its loops in each frame. They need your own `OSAScripts.asi` and the [Python](https://www.python.org) package pefile |
| `ids.py` | shows which model numbers and other lists of the game are still free |
| `pools.py` | shows how full the lists of buildings and dummies are |
| `zones.py` | counts the zones, teleports and similar entries of the map |
| `scripts.py` | lists the waiting times of the scripts in a package |
| `build_before.py` | builds the package with an older `build.py`, to compare |
| `build_now.py` | builds the package without the check that the add-ons are newer than their source |

`crowd.sh` and `osa.sh` do not run from this repository alone. They need a folder for temporary files in the variable `WORK`, with the program `hidden.exe` in it. Its source is `test/hidden.c` in [Script Guard](https://github.com/Jorl17/gtasa-script-guard).
