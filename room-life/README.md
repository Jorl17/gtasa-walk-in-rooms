# Room Life

This add-on brings the walk-in rooms to life: people live and work in them, guests come in from the street, radios and jukeboxes play music, and cinemas show films.

It is only useful together with the walk-in rooms, and it is part of their mod folder. **You do not install it separately.** See [Install in the main readme](../README.md#install). This page explains the settings and the behaviour, for people who make a room or change the add-on.

## Files

`build.py` of the walk-in rooms writes the settings to `AppRecipes.RoomLife.ini`, from what the places say with `kit/music.py`, `kit/life.py`, `kit/film.py` and their `[Crowd.]` sections. So change the file of the place and not the settings.

`AppRecipes.RoomLife.log`, next to the add-on, lists everything that plays and everybody who comes, goes or runs away.

The section `[General]` switches parts of the add-on:

| Setting | Meaning |
|---|---|
| `Music`, `People` | 0 switches this part off. |
| `MusicVolume` | 1 is the normal volume. |
| `MostPeople` | the most people in all places together, normally 60. |
| `Visits` | 0 stops guests from coming in and going out. |
| `Passers` | 4 lets every fourth guest be a passer-by who is at the door. Without this line, nobody is taken from the street. |
| `Errands` | 0 stops the small walks inside a room. |
| `Busy` | lines with a number for each hour, which say how busy a place is. |

## Music

You need [Live Traffic Radio](https://www.patreon.com/cw/peter_99). It reads the radio stations from the files of the game, and every station is at the same point of its song everywhere, also in CJ's car. We create an invisible object at the radio or jukebox and give it a station, through the functions that the mod offers for this.

- Outside, the music is quiet and muffled while the doors to the street are shut.
- It is silent in cutscenes, in the menu and while CJ drives, and quieter in missions. It follows the radio volume of the game.
- CJ can switch a radio or jukebox with the buttons for "yes" and "no" in a conversation. With control set 2 of [GInput](https://github.com/CookiePLMonster/GInput), these are D-pad up and down. A help text shows the right ones.

| Setting in `[Music1]` | Meaning |
|---|---|
| `Point`, `Sound` | the thing, and the middle between its loudspeakers when it has some |
| `Station`, `Hours`, `Volume`, `Reach` | the number of the station in [Live Traffic Radio](https://www.patreon.com/cw/peter_99), the hours of the day, the volume, and the distance where it is silent |
| `Headphones=1` | only CJ hears it, while he stands in front of it |
| `Room` | the middle, the direction in degrees, half the width and depth, the lowest and the highest point |
| `Door1` | a door to the street: model, hinge, and its direction when it is shut. Model 0 is an open doorway |

`Hours` can have a break: `7, 12, 13, 17`.

**Machines.** `Sample=36, 1, 0.75` plays a repeating sound of the game in the place of a station: its bank, its number in the bank and its speed. CJ cannot switch a machine off. When no new frames come, for example in the menu, the sound fades out in one second.

## People who live or work somewhere

Each person has a plan for the day: from which hour on they use which spots, or are out. The table `ACTIONS` in `life.c` contains everything that people can do at a spot, and `kit/life.py` reads its names from there.

- We create people only when CJ is near their home, and only where the camera cannot see it.
- When it is time to go out, they walk to the street. From then on, the game treats them like everybody else.
- When CJ shoots or hurts somebody, they run away until his next visit.

**Missions.** A home can have `Missions=CASINO2, QUARRY`, the names of the scripts of missions near it, and `Outdoors=1, 2`, the points of its ways that are outdoors. While one of these missions runs, nobody goes out or comes in. Somebody who is outdoors goes in, or is removed when the camera does not see them. With `EmptyInMission=1`, the room is empty too.

## Staff and guests

`kit/crowd.py` moves the people of `[Crowd.]` and the `Clerk` of `[Shop.]` from the settings for [Open San Andreas](https://libertycity.net/files/gta-san-andreas/97979-open-san-andreas-interiors-in-the-style.html) into sections `[Place1]` and so on here.

**How many.** All places share the limit `MostPeople`. The people of homes count, and so does everybody whom a script puts into one of the rooms, for example sellers and customers. Passers-by, drivers and people of other mods in the street do not count. At least 25 places in the list of the game stay free for them. The place where CJ is, or the nearest one, gets all its people. Each other place within 65 m gets four, and then the rest. A door or window that CJ cannot look into counts as 15 m further away.

**Appearing.** People appear and disappear only where the camera does not see them, or more than 50 m away. Most windows are solid for the game, so we test the look through them with the doors and windows of the room.

**Guests** come in from the street, walk to a thing, use it, go on to others or out again, and are then passers-by.

- The next one comes after a random pause, which is longer in quiet hours. In missions nobody comes in or goes out.
- We find the things of a room, such as a shelf, a table or a bar, from the animations of its guests (`things.c`). In front of somebody who works at a till, we look for a free place at the counter. A table of needs decides what each person does next (`choice.c`).
- The ways are the `GuestWay` points, the points of a home with the same name, and the door of a shop. We test every other line once, while CJ is near (`visit.c`). Nobody walks to a seat without free floor beside it.

**Staff.** Somebody at a counter turns to a guest who pays there, and looks at CJ when he stands there. People without a counter go on short errands: a few steps to a free point, something with their hands, and back (`errand.c`). Everybody changes to a similar motion from time to time (`FAMILIES` in `visitor.c`).

Somebody who is dead or has fled comes back when CJ has been more than 65 m away.

**[Open San Andreas](https://libertycity.net/files/gta-san-andreas/97979-open-san-andreas-interiors-in-the-style.html)** also creates people, in ways that you could see. `kit/crowd.py` changes the following:

- A script that makes people waits until we set its local variable 4 to 1, and lets them go when it is 0.
- We remove the exits of `[Shop.]`, because customers would be created there in view of the camera. When nobody walks past the shop where CJ is, we bring somebody to one of these points, unseen, but not in missions.
- Its sellers appear without a look at the camera, so we let that happen at 70 m.

| Setting in `[Place1]` | Meaning |
|---|---|
| `Room`, `Opening1` | the room as for `[Music1]`, and a door or window: a point at the outer side of the wall, the direction to the street, half the width, the depth of the wall |
| `Guest1` | model, type, 1 for somebody who raises their hands when CJ aims at them, point, direction, and the animation: file, name |
| `ScriptSeat1` | the middle of the body of somebody whom the script puts on a seat. We keep them there until something happens |
| `Script`, `ScriptSpot1` | the name of the script and how many people it makes, and where they are |
| `Shop`, `Arrival1` | the middle of a shop, the point in front of its door and how far from there [Open San Andreas](https://libertycity.net/files/gta-san-andreas/97979-open-san-andreas-interiors-in-the-style.html) takes passers-by. Where we bring one |
| `Busy`, `Staff`, `Lonely` | which `Busy` line of `[General]` counts, how many of the guests work here and are always there, and 1 for a place without neighbours |
| `Sellers` | how many people [Open San Andreas](https://libertycity.net/files/gta-san-andreas/97979-open-san-andreas-interiors-in-the-style.html) shows here, and where |

## Films and things that turn

**Films.** A screen is a model with one texture. The pictures of the film are other textures in the same archive, and we change the texture every few seconds. The brightness flickers a little, and a weak light in front of the screen shines on the first rows.

**Things that turn.** `[Turn1]` turns one model of the map around its own axis while the camera is within 40 m. It contains `Model`, `Point`, `Turn=x, 1300` (the axis, and degrees in a second) and `Hours`. It starts and stops slowly.

## Many places

There is no limit for the number of places. The lists get their size when we read the settings. `settings.c` keeps the settings file in memory with `fast-settings/settings_file.h`, because Windows reads the whole file again for each key. In each frame we test the distance first, and go on only for what is near CJ or still has people. `scale-test/bench_life.c` measures both.

## Build and tests

Put the `bin` folder of [llvm-mingw](https://github.com/mstorsjo/llvm-mingw) in `PATH` and run this in a shell such as [Git Bash](https://git-scm.com/downloads). It builds the add-on and the tests:

    sh build.sh

These tests need no other files:

- `test_crowd.exe --units` tests visits, actions and passers-by in a small shop. `--units --without` switches these parts off, and then some of the tests must fail.
- `test_room_life.exe` runs the music, and the people of a small house for two days, in a simple world.

These tests need the settings file `AppRecipes.RoomLife.ini` from your own package of the rooms:

- `test_room_life.exe <LiveTrafficRadio.SA.asi> <settings file>` does the same with the homes of the package and with your own [Live Traffic Radio](https://www.patreon.com/cw/peter_99), which is only read.
- `test_crowd.exe <settings file> --all` runs every place for three minutes on a flat floor.
- `test_crowd.exe <settings file> <folder with the town> <way>` walks CJ through a town and counts the people. The top of `test_crowd.c` describes the files. The folder `town` contains ways through Angel Pine, but not the collision of the town.
- `sh run_days.sh <settings file> <place> ...` writes what everybody does in a day to `days/day_<place>.txt`. It also needs that town, and a program `../tools/hidden.exe` that is not in this repository.

These tests need files of the game or of other programs:

- `test_commands.exe <gta_sa.exe>` runs script commands with the code of your own game.
- `test_bass.exe <lib folder of Live Traffic Radio> <game folder>` tests the volume, the filter and the sound of a machine, without a sound card.
- `python tools_py/ifp.py <game folder> --check things.c` compares our animations with the files of the game.
- `python check_commands.py <sa.json>` compares the arguments of our commands with the command library of [Sanny Builder](https://sannybuilder.com).
