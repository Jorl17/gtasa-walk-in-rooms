# How to make a walk-in room, step by step

This is how the Ammu-Nation of Angel Pine was made (`places/ammu_angel_pine.py`), with every problem on the way and its solution. Follow the steps in this order for each place. README.md has the rules and the quality bar.

## 1. Measure before you design

- Find the building, the street door and the room with `assets.near`, `assets.doors()` and `scene.around`. A teleport has two lines: one outside, and one in the room with the same name.
- Compare sizes in the frame of the building (`p.building.local`). Building models are often turned, so sizes in world coordinates are misleading. Write down for the building: the inner space between the walls, the height under the roof, and where each door is. Write down for the room: length, depth, ceiling, and where its door is.
- List the materials of the building with their extents. This shows what is a sign, a window, a painted door or a dark dummy space behind a door.
- Look at the room from inside with at least three pictures, one of them towards each wall that could get a door.

In the example: building 18.0 x 11.5 m inside the walls, roof at 3.3 m. Room 14.8 x 10.3 m, ceiling at 4.0 m. The street door is at x -2.26 of the building.

## 2. Decide how the room goes in

Try these in order, and take the first that works.

1. The door of the room on the street door, without a turn.
2. Turned by 180 or 90 degrees, with a new opening where a wall of the room is free. **Look for a free stretch of at least 1.6 m.**
3. A smaller room of the same kind.
4. The room made shorter, with a new wall where it is cut.

Never mirror a room. Signs would be mirrored, and the shop script would no longer match.

In the example, way 1 failed: the door of the room is at its far right end, so 6 m of the room would stick out at the left. Turned by 180 degrees, the back wall comes to the street, and the street door is in the free 1.7 m between the counter and the ammunition shelf.

## 3. Make it fit in height

Walls, posters and ceiling above 1.2 m are squeezed with `bend(thing, lower_ceiling(...))`. Counters are lower than 1.2 m, so they keep their shape. Small loose things only move down. The lamps in the models move with the ceiling, and the check `lamps` tests that they are below the roof. **Look at the building at night too**, from above and from inside. In the example 4.0 m became 3.12 m. Below a factor of about 0.65 people notice it on the posters.

## 4. Cut the openings

- Cut through both walls, the one of the building and the one of the room, in the model **and** in the collision.
- Close the gap between the two walls with `cut.frame`. **It must reach exactly from the wall of the building to the wall of the room.** Never type the position of the wall of the room from memory: get it with `p.room_wall(...)`. Give the frame the same number of repeats per metre as the wall outside.
- Make the frame solid as well, with `solid.add(...)`, when it is longer than about 0.5 m. Otherwise people step sideways into the space between the walls.
- Tell the checks about each opening with `p.opening(...)`, with the same numbers as the frame.
- Take a picture of **every edge of every opening from close by**: left, right, top and floor, from inside and from outside. A gap of 5 cm is invisible from across the room and obvious to someone who stands there.
- Look at **how every door swings**: `python kit/swings.py <place file without .py>` draws a plan of each floor into out/_swings/ and prints what is wrong. Add `swings=p` to `scene.picture(...)` in your own views as well. A see-through sector on the floor is the way of the leaf, blue for counter-clockwise and orange for clockwise. The upright pink line is the hinge, the yellow marks are the handles, and the thin outlines are the leaf, black when closed and green when open. All of it comes from the numbers that the game gets.
- **A door opens at least 80 degrees to both sides**, because nobody can pull a door in the game. When the leaf hits something, move or shorten the obstacle, use a narrower or lower leaf, set the door deeper into the wall, or use a double door. Do not limit the door to one side.
- Remove the painted door and the dark dummy space behind the old door.
- Remove the old entrance of the room when it sticks out of the building.
- Remove whole posters, shelves and loose things in front of a new door with `cut.without_pieces`. Cutting a poster in half looks wrong.
- A painted door becomes a real door model (`p.add(1533, ...)`) that starts at the left end of the opening.

## 5. Hollow out the building

The collision of a building is often one or more solid boxes. Without this step there are invisible walls in the room. Cut the space of the room out of the collision of the building with `cut.collision`. The picture from above with `collision=True` must show an empty room with only its counters and shelves.

## 6. Connect the shop

- `p.remove_door` takes the teleport away.
- Copy the zone of a finished shop of the same kind from `OSAScripts.ini`. Keep `Interior`, `Area`, `Shop`, `Virtual`, `Aware` and the `Preview` lines. `Rotation` and `Anchor` are in `p.zone_numbers`.
- A doughnut shop: `donuts.Counter` in `kit/donuts.py`. It uses the counter that OSA has at Jim's Sticky Ring, with settings only. The three meals cost $2, $5 and $10.
- OSA reads `[Zone.]`, `[Indoor.]`, `[Shop.]`, `[Crowd.]`, `[SavePoint.]`, `[LockedDoors.]`, `[SwingDoors.]`, `[Mirror.]` and `[Map]` from the file `OSAAddon.ini` in our own folder.

- **People.** Mods and the game put people in closed rooms, and those do not appear in a walk-in room. OSA has three ways to put them there: `Preview` lines for the seller while CJ is outside, `[Shop.<name>]` for a clerk and customers who walk in from the street, and `[Crowd.<name>]` without `Script` for people who are always there. See `places/ammu_angel_pine.py`.
- **A shop that did not work in the original game also needs its icon on the map.** Add it with `p.icon(7, <street door in world coordinates>)`. 7 is the barber. The other numbers are those of the icons in the game, for example 6 for an Ammu-Nation and 14 for Cluckin' Bell. Look first in the script of the game whether the shop already has one.

## 7. Check, look, repeat

Run the place file until every check passes. Then look at every picture as a critical player. The checks do not see everything: they did not notice the flag that hung across the door.

Then run `python kit/audit.py <place>`. It lists things that need a decision: occluders, special zones, things that stand twice, float or sink, large furniture that appears late, and effects outside the room.

**The test in the game is not there to find our mistakes.** Before a place goes into the game, all of these must be clean: the checks, the audit, and your own look at every opening from close by, at the roof from above, and at the back.

## Problems that we had, and how we found them

| Problem | How it showed | Solution |
|---|---|---|
| Invisible walls in the room | Check "nobody can walk to the seller", and grey walls in the collision picture | Step 5 |
| Flag and posters across the new door | Picture from inside | `cut.without_pieces` |
| Ceiling higher than the roof | Comparing heights in step 1 | Step 3 |
| Floor flickers | Check for faces in the same plane | Room floor 8 cm above the origin of the building |
| Back door looked transparent | Picture from the alley | It was only the picture: flag 0x200000 draws both sides |
| The game would draw only the last part of a building with several parts | Comparing our file with the original, chunk by chunk | `dff.write` merges everything into one part |
| Files with other flags and frames than the original | The same comparison | The writer keeps the flags and the render data of the original |
| Our building could lose against the one of [Proper Fixes](https://www.mixmods.com.br/2026/06/sa-proper-fixes/) | Reading modloader.ini | Our folder has priority 76, above all map mods |
| Collision of a building is in an archive with 35 others | Looking for the model in all .col files | `build.py` replaces only that one model in the archive |
| **Gaps beside and above the back door, found in the game** | Not by us. The frame started 5 cm behind the wall of the room, and the check for holes ignored everything near a door | The frame uses `p.room_wall`. The check lets a view through only when it passes both ends of the opening. One of the eyes of the check must stand close to each door |
| **A bright line around the closed front door, found in the game** | Not by us | Measure the door model. The visible opening is 3 cm smaller than the door on each side, and only the collision is wider. New check `door_gaps` |
| **Shelves, guns and posters disappeared when the camera turned, found in the game** | Not by us, because our pictures always draw everything | The game shows a model only while a sphere from its collision file is in view. Ours had the size 0 for models without collision. The bounds now cover the visible model, and `build.py` refuses models where they do not |
| **A door inside that opened to a wall, found in the game** | Not by us. It came with the original room | Every door in the room must lead to a real exit. New check `doors_lead_somewhere`. Only when an exit is impossible: remove the door and close the wall with `p.close_wall` |
| A dark strip instead of the floor in the doorways | Picture from close by | The opening in the room starts just above its floor |
| **CJ could not climb onto the roof, found in the game** | The log of the jump mod said that there is no room behind the rim | The new collision was inside out. In a collision file the points of a face go the other way around than in a model. Use `col.add_faces` for faces from a model. New check `inside_out` |
| **White spots in the air above the roof, found in the game** | Listing the effects of the models: nine lamps at 4.1 m, with the roof at 3.3 m | Lamps are effects with their own positions, and they had not moved with the ceiling. `bend` moves them now. **That was not enough:** the game draws a glow up to 1.5 m closer to the camera than the lamp, so it still came through the roof. `dff.hide_glow_behind_walls` switches on the test of the game for it. The lamp must hang below the solid ceiling. The check `lamps` tests both sides |
| **A thin line between the back door and the wall, seen from the side, found in the game** | Screenshot | The door covered the edge of the opening by only 1 cm, and a door in the game often hangs a little open. It needs 3 cm on each side, and the door is 10 cm inside the outer wall. `door_gaps` asks for 2.5 cm |
| **Painted windows on a shop that people can walk into, found in the game** | The outside had dark painted glass, and the room behind it had a closed wall | Real windows, see README.md. Look through each one from the street and from inside |
| **A desk and a computer the wrong way around, with mirrored signs, found in a picture** | Picture | Texture coordinates and direction were never compared with the person who uses the thing. The check `mirrored` finds texts. The direction of furniture needs the list of README.md |
| Holes in the floor, a gap under a door, a bar without collision, a container from outside in the room | Pictures | The checks in `looks.py` find these now |
| **What did the original building have? ** Nobody had looked | Search of all scripts for points in the rooms | In Puncture Wounds, a mission camera is inside the closed Ammu-Nation and looks out through the walls. Our shop was in its way. `p.mission_camera(point)` hides the room while the camera is there. See the first part of README.md |
| **Truck stop, found in the game:** a thin gap beside a passage, two guests with the same animation, an arcade machine behind a vending machine, a telephone against the wall, doors that block the corridor when they are open, text over the border of a sign, a blurred map poster, showers that nobody understands | The game. The check for holes ignored thin lines, and nothing checked how things are used | The checks `gap` and `use` in looks.py find the first five. The others are rules in README.md |
| **A toilet and a sink the wrong way around, too many joke posters, people who appear outside, found in the pay booth** | The game | The check `backwards`, and the rules about people and humour in README.md |
| **Two kitchen chairs that look past their table, found in the game** | The game. We had written that all furniture has its front at -y, but the dining chairs have it at -x, some office chairs at +y, and most tills have their keys at +y | The table of fronts in SETS.md, and the check `seats`, which finds the front in the shape of each model. When a hit is really fine, use `p.explain('seats: <thing> at (x, y)', '<reason>')` |
| **Posters, maps, magazines and shelves drawn with a few flat shapes, rejected** | The game, and a sheet with every texture of all places | Real pictures from the game with `kit/pictures.py`. Look at the sheet of all textures before each installation |
| **A boxed part of a ceiling with sides that do not meet, visible from one side only, and gigantic house doors inside a restaurant, found in the game** | The game | The check `gap` looks up and down too, the new check `one-sided` finds surfaces that are not drawn from where people stand, and `p.door` has doors of a real size |
| **Flags that stick through the wall, and printed papers with jokes that nobody would print, found at the sheriff's** | The game | The check `clips`, and the rule about papers in README.md. The newspapers of the game on the floor are welcome |
| **A mirror that showed nothing** | The game | The game stores its direction in whole hundredths: `p.mirror` |
| **Every check run took more than a minute, and slowed down a game that was running** | Measured | The pictures are drawn by `kit/fast/draw.c` now, and unpacked textures are stored once. A run takes about 10 s |
| **A wild bush in the bedroom, found in the game** | The game grows plants by itself on grass, also under a building | The add-on hides them inside every room (`Place.space`). Nothing to do for a new place |
| **A door with the handle at the hinge, found in the game** | gen_doorext08 (1506) is made like that, and never swung in the original game | Use the style `front` of kit/doors.py, with `p.swap_door` or `p.door`. Look at both sides of a door of the game before it may swing |
| **Doors that swing into furniture, or open to one side only** | Nobody looked at the way of the leaf | `kit/swings.py` draws and checks it, and `Place.check` runs its checks |
| **An edge that flickers around inner doors, found in the game** | The doors of the game are up to 17 cm thick, our walls 10 cm | kit/doors.py makes every leaf 5 cm thick |
| **The clothes scene hardly starts, found in the game** | The zone was a small upright box in a turned room, and hardly reached the spot where the scene starts: CJ must be within 1 m of the point 258.151, -39.958 of the room CHANGER | Cover most of the floor. Compute the largest box that touches no other room and contains that spot with 1 m around it. In the scene he walks 2.05 m sideways, so 1.2 m behind the door should be free |
| **Icons** | Icons that overlap on the small map: the barber and the restaurant were 21 m apart. An icon covers about 17 m when CJ walks, and about 40 m when he drives | An icon is welcome when it is at least 45 m from every other one, also from those of the game and of other mods. When two are too close, the place with a function for the player keeps it |
| **Rooms cost a lot, even when nobody can see into them** | Reading how the game and Project2DFX use the draw distance: a 100 in the map file is 540 m in the game, and walls do not hide anything | The kit and the add-on do it now. Small own models get a short draw distance from their size. The add-on draws a room only while the camera is on the outer side of one of its openings, and furniture only within 45 or 80 m of it. **Call `p.opening()` for every window and every door to the street, also for doors that are closed.** `save` looks at the building from all sides. When it prints "can see into the room, but no opening faces them", an opening is missing: the room still works, but it is drawn from every side |
| **Too many draw calls: 210 for one counter with three textures** | Counting the materials in the model | `dff.write` joins materials that are identical, so parts can be made one by one. It cannot join different textures or colours, or anything across see-through materials. Put the opaque parts of a model first and the glass last, and use few textures |
| **Too many triangles, for example 24,000 for bottles** | `Place.check` prints the triangles and draw calls of the room with every run | At most 14,000 triangles and 150 draw calls, and these cannot be explained away. A thing below 30 cm has at most 300 triangles when there are many of it. Furniture has at most 300 collision faces: use boxes |
| **People cannot walk past goods that look loose** | The check of the customers found no way, at a counter | A model cut out of a large room model keeps collision that reaches far from what we see. Give each cut piece that holds only goods an empty collision, and give the furniture boxes of its own |
| **A speckled line beside a door** | Pictures from close by showed two surfaces flickering | A piece of a door frame ended exactly on the face of the wall. End it 3 mm short of the face |
| **A weapon on the wall is white, or the run stops with "no such texture"** | Sniper rifle, sawn-off shotgun and Desert Eagle in the Ammu-Nation of Blueberry | The model of a mod can name a texture that the texture archive of another mod, which the game really uses, does not have. Take that texture from the original archive of the game |
| **A door loaded 31 MB of textures** | The archive of the police station has uncompressed textures | Doors have their textures in `ar_doors`. Look at the size of an archive before you use a model of the game: `len(files().get('<archive>.txd'))`. When it is above 5 MB, copy the textures that you need with `p.texture(name, like=...)` |
| **The mirror was also drawn for people on the street** | Comparing its zone with the walls | The zone ends at the wall across the room now. `p.mirror` measures the room when the place is saved |
| **Too many people exist at once** | `room-life/test_crowd.c` walks CJ through a town and counts them | `build.py` gives the people of `[Crowd.]` and the `Clerk` of `[Shop.]` to [Room Life](https://github.com/Jorl17/gtasa-walk-in-rooms/tree/main/room-life). All places share its limit of 15, and the nearest place comes first. The place files stay as they are. Leave the radius out of them |
| **Furniture of the game that stands there eight times is drawn eight times** | `cost.py` counts the draw calls | Nothing to do: `save` joins all plain furniture into a few models (kit/pack.py), and makes plates and other small things of the game simpler. Doors, machines, glass, lamps, and models that `[Zone.]` needs stay as they are. It needs up to four of the 20 numbers of the place, so leave them free |
| **A part of the building was white in the game** | A texture from our own archive on the model of the building, which looks only in its own archive | The check `texture` compares the names with the archives that the game uses. Put such parts into a model of ours |
| **The ground shines through a floor** | dinerfloor01_128 of the game is partly see-through | The check `texture` finds it. Use another texture |
| **Rooms of two places on one building** | The check `inside` failed because of the doors of the neighbours | It uses the building of the game now. `neighbours` finds a room that reaches into another one |
| **Two floors** | The checks looked at one plan | They run once for each floor, and find the floors from the heights of `p.goals`: give goals on every floor. Tell the kit about each stair with `stairs.add(p, foot, top, width, steps)` |
| **Pieces of land whose origin is far away** | The walk check fell into a hole beside the building | `Place` adds the ground around the building by itself |
| **A building with a turning sign on its roof** | Its model is in an `anim` line of the map files, and the kit did not know it | `Place` reads these models now, and `save` keeps the moving parts. The building has several meshes: change only the one of the walls, and give all of them to `change_building` in the same order |
| **A model of the map stands in several places** | Another house showed the openings of ours | `Place.check` finds it. Give the building a number of its own and a `Swap=` line, as in places/trailer_angel_pine.py |
| **"Only visible from 30 m"** | The audit printed the number of the map file | The real distance is 5.4 times as large, so 162 m, and then the thing fades. The audit prints the real one now |
| **CJ climbed through the ceiling of the house into the attic, found in the game** | [Dynamic Locomotion](https://www.patreon.com/c/MrRealistic) found the edge of a surface in the attic, 3.34 m up, and did not see the ceiling at 2.55 m between him and it | Being solved in thin-fences: an edge counts only when the space between is free |
| **The save point started while CJ walked past outside, found in the game** | The game reacts to a pickup within about 1.4 m, through walls, and the icon was in a corner of the bedroom | At least 1.9 m from every place where CJ can stand outside of that room. kit/saving.py checks it |
| **Lamps of the house visible from outside and from other rooms, found in the game** | Project2DFX makes every glow visible from 3000 m. For lamps with the flag "check obstacles", which `hide_glow_behind_walls` sets, the game draws the glow over everything and only looks for buildings on the line to the camera. A door is an object, so the lamps were visible through closed doors, from any distance | The add-on compares the glow of every lamp among our things with the depth of the picture, and shows it only up to 45 m. This is automatic for new rooms. Not yet looked at in the game |
| **White glows on the roof, a second time** | Screenshot at night | See above: moving the lamps was not enough |
| Every check run took 19 s | Measuring each check | The check for holes draws only the room and its building, in four processes |
| White surfaces in pictures | Textures were in a parent archive | `txd.image` follows the parents from the IDE files |
| Lamps of a moved room of the game stayed where they were | Listing the effects of the moved models | The effects of a model have their own positions. Move them with `dff.move_effects` |
| The porch of a building was blocked after its room went in | The walk check could not get through | The room of the game had collision for a hidden passage behind its door. Cut it out of the room's collision |
| Cutting the inside of a building also removed the floor, sides and low roof of its porch | Pictures | Leave the textures of the porch out of the cut, and cut narrowly |
| No ground beside a building in the desert | The walk check found no floor | The centre of a ground model can be more than 60 m away. Add the ground models to `p.context` |
| Furniture of a room of the game could be walked through | Walking checks and pictures | Its collision is missing in places. Add boxes for it |
| **The windows of a turned or moved room of the game showed dark wall** | Pictures of the Cluckin' Bell of Fort Carson | `p.put` returns new things. Pass `cut.window` the wall that `p.put` returned, not the one that went in |

## Before anything is installed

1. `python kit/build.py <empty folder>`, then read every model and collision file again.
2. Compare one changed building with its original: chunk tree, flags, number of parts, number of the model in the collision.
3. No two places change the same building. `build.py` stops when a model number is used twice, belongs to a mod, or is in a kind of line that `kit/model_numbers.py` does not know. Then add that kind of line to `IN_SETTINGS`, `IN_SCRIPTS` or `translate()` there, and run `python kit/test_model_numbers.py <empty folder>`.
4. Install only with the game closed and after a backup.

## Known limits

- The box of an OSA zone has straight sides. For a building at an angle it also covers a part of the street. Not tested yet: what the shop script does when CJ stands there.
- The checks do not know light. Look at the first result in the game.
- The pictures have no shadows and no reflections.

## The first places

All in Angel Pine. The Ammu-Nation is tested in the game.

| Place | Notes |
|---|---|
| Cluckin' Bell | Building `cuntw_dinerwst` (18237), teleport FDCHICK at (-2155.0, -2460.3) |
| The house that the player can buy | Building `cxrf_savhus2_` (3356), teleport SVCUNT at (-2075.9, -2312.6). It has a save point and a wardrobe, and the purchase must keep working. OSA has examples: `[SavePoint.Mulholland]`, `[Zone.SantaMariaWardrobe]` |
| Sheriff | Building `wtown_bits2_05` (18203, shared), teleport E_GF5 at (-2161.6, -2385.3), room `barbara-cop`. This one is difficult |
| Restaurant | Building `cuntw_restrnt1` (18239), teleport DINER2 of [Enterable Hidden Interiors](https://libertycity.net/files/gta-san-andreas/222241-enterable-hidden-interiors-repatched.html) at (-2104.0, -2342.1) |
| Barber shop | Shop front `shphr1hi` ("Belle Maitresse, Beauty Salon, Barber Shop") in `wtown_bits2_05` (18203, shared). Nobody can enter it in the game. Try to make it a barber shop that works, with a room and the script BARB, as in `[Zone.BarberIdlewood]` |
| Tony's furniture store | Shop front `shpton256hi` in `wtown_bits2_05` (18203, shared). Nobody can enter it in the game. A believable store with furniture of the game, without a script |
| Truck stop, pay booth | Building `cw_fuelpay` (18283), teleport X7_11S of [Enterable Hidden Interiors](https://libertycity.net/files/gta-san-andreas/222241-enterable-hidden-interiors-repatched.html) at (-1623.6, -2693.3), east of Angel Pine. The 24/7 room is far too large for the building |
| Truck stop, main building | Building `cw_tsblock` (18282), teleport X7_11S at (-1562.6, -2733.0). The same problem |
| An ordinary building | `cuntw_weebuild` (18241) at (-2111, -2481), next to the Ammu-Nation. It never had a room |

## Ideas for later

- Ammu-Nations with a shooting range. OSA has one: `[Zone.AmmuDowntown]` with the scripts SHOOT and SHRANGE.
- Houses that nobody could enter before, with furniture from the rooms of the game.
- CJ's house is the model for doors: every door to the outside works, on both floors.
