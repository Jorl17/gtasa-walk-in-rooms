# The kit for walk-in rooms

This folder contains the places, one [Python](https://www.python.org) file for each building, and the scripts that build and check them. Use it to give another building a room that people can walk into without a loading screen.

If you only want to play with the rooms, see the [main readme](../README.md).

We only add files. [Open San Andreas](https://libertycity.net/files/gta-san-andreas/97979-open-san-andreas-interiors-in-the-style.html), the game and the other mods are not changed. [Open San Andreas](https://libertycity.net/files/gta-san-andreas/97979-open-san-andreas-interiors-in-the-style.html) runs the shops in these rooms.

## What you need

The same as for building the rooms, see the [main readme](../README.md#what-you-need): the game with its mods, [Python 3](https://www.python.org) with [Pillow](https://github.com/python-pillow/Pillow) and [NumPy](https://github.com/numpy/numpy), and the environment variable `SA_GAME` with the folder of the game. Build the two add-ons first, because `build.py` copies them into the mod folder.

## Make a room

1. Read [METHOD.md](METHOD.md). It contains the steps in their order, and the problems that I had with their solutions. Then read [`places/ammu_angel_pine.py`](places/ammu_angel_pine.py), the example that it describes.
2. Find out what the building and its room have in the original game, see [Do not take anything away](#do-not-take-anything-away).
3. Write `places/<name>.py` with `Place('<Name>', '<building model>', (x, y), <first number>)`. A place can use 20 model numbers from the first one on. For a new place, use a block from 100000 on, for example 100000 or 100020. They are only names for your models. `build.py` gives them their numbers in the game.
4. Run it again and again while you work:

       python places/<name>.py

   At the end it must print "every check passed". It saves the models and pictures of the place in `out/<Name>/`.
5. Look at the pictures in full size, and fix what looks wrong.
6. Add the name of the place to `finished.txt`, and build the mod folder:

       python kit/all.py <mod folder>

   This runs all places and then `kit/build.py`. When all places are already built, `python kit/build.py <mod folder>` is enough.

## Do not take anything away

A new room may add things, but everything that the player can find in the original place must still be there. Changing where a door leads can remove something that exists only behind it. Look for the following, and make sure that each one works in the new place or can still be reached:

- **Pickups:** weapons, collectibles, clothes, save points and properties. `python kit/contents.py <teleport> <x> <y>` lists what the scripts and maps have in the room and outside.
- **Missions, girlfriends and events** in the building, in its room or in front of it. Some cameras of missions film from inside a closed building, because the game does not draw walls from behind.
- **Things that people use or that move:** machines, televisions, games, seats, and people who work there.
- **Places to eat, drink or dance on a date.** The game counts them only through the original teleport. `p.date_door(<teleport>)` brings it back during a date. The names DINER1, DINER2, REST2, FDREST1, TSDINER, FDCHICK, FDPIZA and FDBURG are places to eat.
- **Other buildings with the same room.** That room stays in the game, and only the door of your building leads elsewhere.

**A mission that plays in the room stays in the original room.** Moving its points could break it, and there are saves in which most missions are still ahead. While the mission runs, the original door is back and ours is shut. Use `p.mission_door(<teleport>, <name of the script>)` for this. Two rooms stay as they are, because they stand in the street without a teleport and missions use them: the liquor store near Blueberry (`cos_liqinside`) and the bank of Palomino Creek (`sw_bankbits`).

## What a good place is like

- **The outside looks the same.** The signs, windows and textures of the building stay. A painted door becomes one that opens, at the same place, and every door that you see from outside should work.
- **The room fits the building.** It has the size of the outside and belongs to this kind of place. The original rooms are often larger than their buildings, so leave out what does not fit, and do not stretch things so that people notice.
- **The player recognises it.** When the place has a room in the game, compare pictures of both from the same points of view. Bring over the few parts that make people recognise it, usually the arrangement, the walls and floor, the door, the lamps and two or three special things.
- **It is 1992 in San Andreas.** Use only brands, places and people of the game. Nothing is newer than 1992. What you invent must not contradict the game. Most papers and signs are ordinary, and at most one or two in a room are a joke.
- **It fits the story.** Some places belong to a person or a mission. A place that nobody should enter yet stays locked, with `[LockedDoors.]` and the flag of the game. A place that changes has two versions, with a `[State.]` section of [Open San Andreas](https://libertycity.net/files/gta-san-andreas/97979-open-san-andreas-interiors-in-the-style.html), as in `places/catalina_cabin.py`.
- **People can walk** from the street to each part of the room and out of the other doors.
- **The shop works.** [Open San Andreas](https://libertycity.net/files/gta-san-andreas/97979-open-san-andreas-interiors-in-the-style.html) moves the points of the shop script with one rotation and one offset. So the counter, the seller and these points must stay in the same arrangement as in the original room. You may lower things and remove decoration. Never mirror a room.

## Details that people notice

**Doors**

- The doors of the game (`gen_door...`) are 1.5 x 2.5 m and look much too large inside. Use `p.door(style, hinge, degrees, limits)` there: 0.95 x 2.10 m, with the styles panel, dark, office, steel, kitchen, worn, push and glass.
- Doors of shops are see-through: `shop` (1.50 x 2.42 m) for the large doors at the front, and `shop_narrow` (0.95 x 2.10 m).
- Make the opening 0.89 x 2.07 m, so that the door covers its edges.
- A door that is open to either side must not close off a corridor. In narrow places, use an open doorway with a short wall for privacy.

**Windows**

- Windows that you see from the street must be see-through, with the room behind them. Cut the painted window out of the model and out of the collision, and put a frame and a thin pane of transparent glass there. Give the pane collision, so that nobody walks through it.
- Set `Windows=1` in the `[Indoor...]` section, as in the zones with windows in `OSAScripts.ini`.
- Leave a window painted only when an open one makes no sense, for example at a store room or a cell.

**Furniture and things**

- Everything with a front faces the person who uses it. The clerk sees the screen and the drawers, and visitors see the closed front of a desk. The check `backwards` finds things with their front against a wall, and `seats` looks at chairs, tills and computers, but they do not find everything.
- Everything that people use has at least 1 m of free space in front of it.
- Look at each edge of every door and window from close by and from both sides.

**People**

- People are inside already when CJ arrives. Use `[Crowd.<name>]` for this. Guests from the street with `[Shop.<name>]` are an extra. Two to five people are enough for a small shop, and nobody may appear where CJ can see it.
- Two people in view never have the same animation.

**Pictures and text**

- A printed notice contains only what an office prints. What somebody wrote by hand is in handwriting, on a note with a pin or tape.
- Text stays inside its sign, with a margin of at least 5 %. Measure it with `draw.textlength`. At 256 x 256 only large letters are readable, so use up to 1024 x 1024 for a large sign.
- Do not draw people, animals, landscapes, products or maps with shapes. `kit/pictures.py` gets pictures from the game: `photo(eye, target)` of any place, `state_map(low, high, size)` with `on_map` for names, and `crop(archive, texture, box)` for faces and products.

## Checks

Each place runs many checks. `kit/looks.py` finds mirrored signs, holes in the floor, thin gaps between walls, machines that nobody can reach, doors that block the way, surfaces that exist only from one side, things that stick through walls, and more. Fix the cause of a problem. Only when it is fine as it is, write `p.explain('<words of the problem>', '<reason>')`.

- The check `game` finds points of scripts inside the building.
- The check `backs` looks into every window and door from outside for walls and shelves that show their back.
- `Place.check` also looks whether a sign beside the road stands on a road, in something or over a slope.

## Tools in `kit`

| File | What it does |
|---|---|
| `assets.py` | the files, models, placements and doors of the game with all mods, as the game sees them |
| `dff.py`, `col.py`, `txd.py` | read and write models, collision and textures |
| `scene.py` | placed things, moving a room, and pictures. `scene.picture(things, eye, target)` draws what a player sees, and `cut=<height>` shows a building from above |
| `cut.py` | openings in models and collision, removing pieces in front of a door, the inner faces of an opening |
| `place.py` | one building with its room. `bend` with `lower_ceiling` makes a room lower |
| `sets.py` | ready parts of rooms: counters, shelves, booths, a bathroom, a kitchen, windows with drapes and more. [SETS.md](SETS.md) lists them |
| `flat.py` | `Model`: walls, boxes and other flat faces of a room |
| `checks.py` | walking, points outside the building, holes, faces that flicker |
| `looks.py` | what people see at once, see [Checks](#checks) |
| `visible.py` | when each thing of a room is drawn: draw distances, and the openings and groups for our add-on |
| `pack.py`, `simple.py` | reduce the models, draw calls and triangles when a place is saved |
| `seats.py` | seats, tills and computers that look the wrong way. `python kit/seats.py <model number>` prints the front of a model |
| `open_round.py` | cups, pots and other small bodies that look empty or have a gap at the edge. `python kit/open_round.py <place file without .py>` lists every finding |
| `stairs.py`, `textures.py`, `saving.py` | checks for stairs, for textures that the game does not find, and for save icons |
| `cost.py` | triangles, draw calls, collision faces and people of a place, with their limits |
| `icons.py` | icons on the map that are too close to each other |
| `music.py`, `life.py`, `film.py`, `crowd.py` | music, people and films for [Room Life](../room-life/README.md) |
| `all.py`, `build.py` | run the finished places, and pack them into one [Mod Loader](https://github.com/thelink2012/modloader) folder |
| `model_numbers.py` | gives the models their numbers in the game. `model_numbers.json` has the table |
| `map_regions.py` | an option that is off: furniture in map files that the game loads only near CJ. It still needs a test in the game |

The files `test_*.py` in `kit` are the tests of these tools.

## Your own models and textures

- `p.texture(name, picture)` puts a [Pillow](https://github.com/python-pillow/Pillow) image into the archive of your place. `p.texture(name, like=(archive, texture))` copies one of the game.
- `p.make(parts, position, collision)` puts a model of yours into the room and uses one of the 20 numbers. Put several small things that stand together into one model.
- Give each thing its true size and thickness, and colours for day and night on its points like the models around it. Without them it is too bright at night.
- Models are visible only from the front of each face, except when their flags contain `0x200000`.

## Good to know

- **Measure in the frame of the building,** with `p.building.local(point)`. Building models are often turned.
- **A smaller room of the same kind** can fit better than the original one. `assets.doors()` lists all rooms, for example X7_11S, X7_11B, X7_11C, X7_11D, X711S2 and X711S3 for the 24/7 shops. Then `Interior`, `Area` and `Shop` in the zone are those of that room.
- **Shared building models.** Pass `shared=True` to `Place` when other places use the same model, and change only your part of it. The places are joined afterwards with `after='<other place>'`.
- **Large buildings.** The point `at` of a `Place` can be the street door, also when the origin of the building is up to 400 m away.
- **Collision** of buildings is often solid. Take out the space of the room, or people walk into invisible walls. `cut.collision(..., flush='X')` also removes a wall that is exactly in the plane of that side.
- **Doors of the game** such as `gen_doorshop..` and `gen_doorext..` swing open by themselves when the teleport is gone. When the building has only a painted door, add one of these models at the same place. Remove teleports of other mods to the same building with `p.remove_door`.
- **Mirrors** work, with `p.mirror(name, corners)`. Put a plain pane 2 cm behind it, for when it is off.
- **A cellar** with corners, or a tunnel, is several calls of `p.cellar(low, high)` with boxes that touch. Only one of them needs a stair.
- **A stair with a handrail** needs a width of at least 1.1 m. Put the inner side of the rail on the edge of the steps or outside of it. Tell the checks about the stair with `stairs.add(p, foot, top, width, steps)`, with the free width between the rail and the wall.
- **Signs.** `p.wall_sign(parts, position)` is a sign on an outer wall. `p.roadside_sign(parts, x, y, degrees)` is a sign beside a road, and finds the ground itself. `places/roadside_wonder.py` has three.
- **Other tools.** `p.move(name, near, by)` moves a thing of the map together with its simple copy for far away. `p.opening(..., degrees=, around=)` is an opening at an angle. `cut.window(p, wall)` cuts the hole for a window that `sets.window()` has made. `kit/test_place.py` shows each of them.
- **Sharper pictures.** `scene.picture(..., textures=512)` uses more than the 128 pixels of the checks, and `textures={'my_signs': 1024, None: 256}` does it for single textures.
- **People in photos.** `film.person(model, at, looks_at)` is somebody with the arms down. With `arms_down=False`, the arms stand out as in the model file.
- **The box of a zone** in [Open San Andreas](https://libertycity.net/files/gta-san-andreas/97979-open-san-andreas-interiors-in-the-style.html) has straight sides. Keep it close to the room, so that it covers as little of the street as possible.

## Other files here

[BRIEF.md](BRIEF.md) contains more rules for places, for example for music and for people with a plan for the day. `later` contains places that are not finished. `spread.py` and `map_of_places.py` draw maps of the places, and `sheet.py` puts the pictures of a folder on one sheet. `fleet` contains [my own scripts](fleet/README.md) for many places.
