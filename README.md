# Walk-in Rooms for GTA San Andreas

Lets you walk into 219 buildings of GTA San Andreas without a loading screen: shops, houses, diners, police stations, farms, workshops and more. Through the windows you see the room from the street, and the street from the room. People come in, look at things, pay, talk and leave again.

[PLACES.md](PLACES.md) lists every place.

**I am still working on the rooms.** Some are not good yet, and there will be new ones.

This is the largest part of [my custom GTA San Andreas mod set](https://github.com/Jorl17/gtasa-mods), the way in which I play the game.

## What you need

- GTA San Andreas **1.0 US** (`gta_sa.exe`). If you have the Steam or the Rockstar version, downgrade it to 1.0 US first.
- [Mod Loader](https://github.com/thelink2012/modloader), [CLEO](https://github.com/cleolibrary/CLEO4) 4.4.4 with [CLEO+](https://github.com/JuniorDjjr/CLEOPlus) 1.2.0, and an [ASI loader](https://github.com/ThirteenAG/Ultimate-ASI-Loader).
- [Open San Andreas](https://libertycity.net/files/gta-san-andreas/97979-open-san-andreas-interiors-in-the-style.html) 1.0.8.2, the build of 22 December 2026. It runs the shops in the rooms.
- [Live Traffic Radio](https://www.patreon.com/cw/peter_99) 2.0, for the music in the rooms.
- [Python 3](https://www.python.org) with [Pillow](https://github.com/python-pillow/Pillow) and [NumPy](https://github.com/numpy/numpy), and [llvm-mingw](https://github.com/mstorsjo/llvm-mingw), to build the rooms.

The rooms are tested only with my own setup, which also contains [SA Proper Shaders](https://www.patreon.com/djjr) 12-26, [RoSA Project Evolved](https://www.patreon.com/jessica_natalia), [Enterable Hidden Interiors Repatched](https://libertycity.net/files/gta-san-andreas/222241-enterable-hidden-interiors-repatched.html) 4.0, [Dynamic Locomotion](https://www.patreon.com/c/MrRealistic) and [Jolt Physics](https://www.patreon.com/MrRealistic/posts/gta-trilogy-jolt-173433395). If you use [Proper Shaders](https://www.patreon.com/djjr), also install [Dry Rooms](https://github.com/Jorl17/gtasa-dry-rooms), because otherwise it rains in the rooms.

## Install

There is no finished package to download. The rooms use models and textures of Rockstar Games, which I may not share, so the scripts take them from your own copy of the game.

1. Install everything under "What you need", so that your game is as you want to play it. Then download this repository.
2. Set the environment variable `SA_GAME` to the folder with `gta_sa.exe`, and put the `bin` folder of [llvm-mingw](https://github.com/mstorsjo/llvm-mingw) in `PATH`.
3. Run `sh build.sh` in the folder `room-addon` and again in the folder `room-life`, in a shell such as [Git Bash](https://git-scm.com/downloads).
4. Run this command in the folder `walk-in-rooms`. It builds and checks every place, up to four at the same time, and writes one mod folder:

       python kit/all.py <new empty folder>

   Each place must end with "every check passed". Otherwise no mod folder is written.
5. Close the game. Move the new folder into `modloader` with the name `App Recipes Walk-in Rooms`. [Dry Rooms](https://github.com/Jorl17/gtasa-dry-rooms) looks for this name.
6. Start the game. Good places to begin are the shops of Angel Pine.

To remove the rooms, save outdoors first, and then delete the folder.

I normally install my whole game with [App Recipes](https://github.com/Jorl17/app-recipes), my personal installer. You do not need it here.

## How it works

We do not change the files of the game or of other mods. The mod folder contains new models, collision, textures and map files, and settings for [Open San Andreas](https://libertycity.net/files/gta-san-andreas/97979-open-san-andreas-interiors-in-the-style.html) and for two add-ons.

- **The building** is replaced with a copy of the model, with an opening for each door and window, and space inside. The room is in that space, so there is no teleport and no loading screen.
- **The shops** are run by [Open San Andreas](https://libertycity.net/files/gta-san-andreas/97979-open-san-andreas-interiors-in-the-style.html), which moves the points of the original shop into the new room.
- **`AppRecipes.WalkInRooms.asi`** does what models cannot do. The original room is back for missions and dates that take place there. The add-on also shows icons on the map, keeps save icons working, stops plants from growing through the floor, and does not draw things that nobody can see.
- **`AppRecipes.RoomLife.asi`** adds the people, the music and the films.

## What is in here

| Folder | Content |
|---|---|
| [`walk-in-rooms`](walk-in-rooms/README.md) | the places, and the kit of scripts that builds and checks them. Read this if you want to make a room |
| `room-addon` | the source of AppRecipes.WalkInRooms.asi. The comment at the top of `room_addon.c` explains its settings |
| [`room-life`](room-life/README.md) | the source of AppRecipes.RoomLife.asi, with its settings |
| [`scale-test`](scale-test/README.md) | measurements with up to 1,000 places |
| `plugin-log`, `fast-settings` | code that my other add-ons use too |

## Tests

The checks of the rooms run while they are built. The tests of [Room Life](https://github.com/Jorl17/gtasa-walk-in-rooms/tree/main/room-life) are described in [its readme](room-life/README.md#build-and-tests). `build.sh` in `room-addon` builds these tests:

- `test_room_addon.exe <new file>` uses copies of the lists of the game and needs no other files.
- `test_exit.exe <gta_sa.exe>` checks where CJ comes out when he leaves an original room, with the code of your own game.
- `test_zone.exe <OSAScripts.asi>` checks how [Open San Andreas](https://libertycity.net/files/gta-san-andreas/97979-open-san-andreas-interiors-in-the-style.html) turns points of a room into points of the street. It needs the file from your own [Open San Andreas](https://libertycity.net/files/gta-san-andreas/97979-open-san-andreas-interiors-in-the-style.html).

`test_push.c` checks whether people get through a swinging door. `build.sh` does not build it. It also needs your own `gta_sa.exe`.

## Licence

GNU General Public License, version 3, see [LICENSE](LICENSE). GTA San Andreas, with the models and textures, belongs to Rockstar Games, and the other mods belong to their authors. This project has no connection to them.
