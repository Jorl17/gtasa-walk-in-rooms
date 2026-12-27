# Brief for everyone who builds a place

Your message names the place, its file, its model numbers and what is special about it. Everything here counts as well.

## Read first

1. `README.md` completely: rules, what a place has now, shared parts, the original room, the year 1992, doors, people, humour, pictures.
2. `METHOD.md` completely: the steps, and a table of every mistake so far.
3. `SETS.md`, the list of shared parts in `kit/sets.py`.
4. `places/ammu_angel_pine.py`, the finished example, and the place in `places/` that is most like yours.
5. The kit functions that you use.

## Before you build

- Find out what the building and its room have, with `python kit/contents.py <teleport> <x> <y>`, the notes in `OSAScripts.ini` of [Open San Andreas](https://libertycity.net/files/gta-san-andreas/97979-open-san-andreas-interiors-in-the-style.html), and the source text at the end of the script files (.cs, .s) of [Enterable Hidden Interiors](https://libertycity.net/files/gta-san-andreas/222241-enterable-hidden-interiors-repatched.html). Missions, cutscenes, cameras, pickups, save points, dates, machines and shops must keep working or stay reachable. If you cannot keep one of them, stop and report.
- When the building model is on the map more than once, change only this one: `[Map] Swap=<model>, <ours>, x,y,z` in `Place.map_lines`. `places/trailer_angel_pine.py` does it.

## Quality

- Every place is tested in the game, and strictly. Go through the table in `METHOD.md` line by line for your place. Write down at least five things that look wrong in your own pictures, and fix them.
- The room has the real size of the outside.
- People reach every room of a home or a shop from every other one without going outside, and every way is at least 0.9 m wide. Rooms with their own street door, as in a motel, are the exception. If the building does not allow it, report the measurements before you build anything else.
- Windows are real, and people see in and out. No furniture, wall, shelf or closet crosses a window. Drapes and blinds fit their own window, computed from it.
- Doors have a real size (`p.door`, `p.swap_door`), and the handle is on the side away from the hinge, on both sides. Nothing of the map stands before a door.
- A save icon, or any other pickup, is at least 1.9 m from every place where CJ can stand outside of its room, because the game reacts to it through walls. It is also 2.5 m from the point where he comes out, and 2 m from doors.
- Every sign fits what is next to it. Nothing looks like a few coarse pixels from 0.7 m away. Real pictures from the game (`kit/pictures.py`) instead of drawn ones. A joke is not needed; if there is one, it is dry and small.
- Real sizes: a cup is 9 cm high, a plate 25 cm wide, a table 74 cm high, a counter 95 cm, a door 2.05 m. A sink has a tap, a cooker has rings and knobs, cans stand on their shelf and not in it, nothing is wider than what it stands on, and nothing hides a sign. Draw each table with its chairs from straight above, because a wide view at an angle misleads.
- No empty halls. When a building is deeper than the place needs, close the back with a wall: only what people see from the street has the full size. A small full room is better than a large empty one.
- Every chair looks at its table or desk, every sofa at something, and the till at the clerk. A player sees a chair that is turned the wrong way at once. Look at each of your views in full size (1600 x 1000), one by one, not on a sheet, and check every seat from above.
- **The models of the game have their fronts on different sides.** At -x: the dining chairs 1739, 1811, 2079, 2120, 2122, 2123, 2124, 2310, 2636, 2788 and 2807. At +y: the office chairs 1806, 2309 and 2356, the steel chairs 1721 and 1722, the booth benches 2639 and 2808, and the keys of the tills 1514, 2369, 2422, 2753 and 2771. At -y: sofas, armchairs, the chairs 1720, 1810, 2096 and 2121, televisions, and the keys of the checkout 1984. `python kit/seats.py <model number>` prints the front of any model, and SETS.md has the whole table. A seat without a table has at least 1.5 m before it to a bare wall, or a window with its sill below 1.2 m.
- Fronts face the person who uses the thing, and there is free space to walk and to use it.
- Few models and few materials: draw calls cost more than triangles. A whole place with one floor has at most 14,000 (with two floors or a cellar 18,000, see `p.cellar` and `p.part` in kit/place.py and places/ammu_blueberry.py). In numbers: at most about 14,000 triangles and 150 draw calls. One run of its checks takes less than 60 seconds.
- No real brands, bands or persons. The world of the game has its own.
- A map icon only for a place that the player looks for, and at least 45 m from every other icon, also those of the game and of other mods. Propose it in your report, do not add it yourself.
- People: staff and guests through `[Shop.]` and `[Crowd.]`, as in the examples. Somebody else adds animations later, so report where people stand and sit, with points and headings.

- Music, televisions and people with a day plan: see the part "Music and life" below. A place that people visit has a free way from the door to the counter and to the seats, at least 0.9 m wide.

## Music and life

**Most places are silent.** Music belongs where one would expect it in 1992: a jukebox in a diner, a radio at a barber, a record shop. When you doubt, leave it out. The add-on in `room-life` plays the stations of the game, quietly outside while the door is shut, and CJ can switch each thing.

A radio, a stereo, a jukebox or a television, with a local point at its front:

```python
import music
music.add(p, 'radio', (2.75, 0.45, F + 1.2), 'CSR 103.9', hours=(8, 20), volume=0.4, reach=12)
```

- `speakers=[point, point]` is for loudspeakers that are somewhere else. `hours=(0, 0)` means that it is silent until CJ switches it on.
- Remove `Audio=` from the `[Indoor.]` of a place with music, because that sound can be music as well.
- A doorway without a door is a local point on the floor: `doors=[point]`.
- **The station comes from this table.** The check compares your call with it. Neighbours in one town never play the same. When your place is missing here, say so in your report, with the thing and the story, and call `music.add` with the station that you propose.

In a city, a place more than 1 km away from another one with the same station gets its district as town, for example Los Santos (Jefferson).

| Place | Town | Thing | Station | Hours |
|---|---|---|---|---|
| SmallBuildingAngelPine | Angel Pine | radio | K-Rose | 8-20 |
| BarberAngelPine | Angel Pine | radio | WCTR | 8-19 |
| PawnAngelPine | Angel Pine | radio | K-DST | 9-18 |
| RestaurantAngelPine | Angel Pine | jukebox | Master Sounds 98.3 | 9-23 |
| SFRestaurant | San Fierro | record player | Master Sounds 98.3 | 12-24 |
| OldStripBarLV | Las Venturas | jukebox | Master Sounds 98.3 | 0-6 and 15-24 |
| BowlingLV | Las Venturas | jukebox | Bounce FM | 12-23 |
| TaxiDepotLV | Las Venturas | radio | K-Jah West | 0-7 and 18-24 |
| SurfSnacksSantaMaria | Los Santos | radio | Bounce FM | 9-21 |
| BeautyLS | Los Santos (El Corona) | radio | Bounce FM | 9-20 |
| BoatEnginesSF | San Fierro | radio | WCTR | 6-18 |
| RailClubLV | Las Venturas | radio | K-Rose | 14-22 |
| PalomaNeon | Las Venturas | radio | K-DST | 9-19 |
| PlateWorksLV | Las Venturas | radio | K-DST | 8-18 |
| SlotRepairLV | Las Venturas (Whitewood Estates) | radio | K-DST | 8-18 |
| BottledShips | Fisher's Lagoon | radio | K-Rose | 7-11 and 14-17 |
| RecordsAngelPine | Angel Pine | record player | Radio X | 10-18 |
| RecordsAngelPine | Angel Pine | headphones | K-Jah West | 10-18 |
| RecordsAngelPine | Angel Pine | headphones | SF-UR | 10-18 |
| TrailerAngelPine | Angel Pine | record player | Radio Los Santos | by hand |
| FarmFernRidge | Fern Ridge | television | WCTR | 18-22 |
| BarberDillimore | Dillimore | radio | K-DST | 8-19 |
| MiniMartDillimore | Dillimore | radio | CSR 103.9 | 8-20 |
| LocalsTavern | Montgomery | jukebox | K-Rose | 11-24 |
| PalominoShopFlat | Palomino Creek | stereo | CSR 103.9 | 18-23 |
| MusicStorePalomino | Palomino Creek | stereo | Master Sounds 98.3 | 10-19 |
| RowDillimore | Dillimore | stereo | Master Sounds 98.3 | 9-20 |
| TrailerMontgomery | Montgomery | radio | K-DST | by hand |
| LaserShopPalomino | Palomino Creek | radio | K-Rose | 8-18 |
| BarberQuebrados | El Quebrados | radio | Master Sounds 98.3 | 8-19 |
| RoadsideQuebrados | El Quebrados | radio | WCTR | 6-23 |
| ShopsQuebrados | El Quebrados | radio | K-DST | 8-19 |
| HarborBayside | Bayside | radio | WCTR | 7-19 |
| BoardingBayside | Bayside | radio | K-DST | 8-22 |
| RestaurantBarrancas | Las Barrancas | jukebox | K-Rose | 11-23 |
| DoughnutsFortCarson | Fort Carson | radio | K-Rose | 6-20 |
| HouseFortCarson | Fort Carson | radio | K-DST | by hand |
| DesertHouseCarson | Fort Carson | stereo | Master Sounds 98.3 | by hand |
| BowlingCarson | Fort Carson | jukebox | Bounce FM | 11-23 |
| LilProbeInn | Rainbow | jukebox | K-DST | 11-23 |
| MistysGarcia | San Fierro | jukebox | K-DST | 12-24 |
| TuffNutDonuts | San Fierro | radio | CSR 103.9 | 6-23 |
| DinerCarSF | San Fierro | jukebox | K-Rose | 6-24 |
| GannetBayside | Bayside | radio | K-Rose | 8-22 |
| DesertRocks | Bone County | radio | WCTR | 7-19 |
| GolfClubLV | Las Venturas | radio | WCTR | 10-23 |
| HouseVenturasWest | Las Venturas | stereo | CSR 103.9 | by hand |
| HouseTierraRobada | Tierra Robada | radio | K-DST | by hand |
| FalloutShelter | Los Santos | radio | K-Rose | by hand |
| FireStationLV | Las Venturas | radio | Radio X | 8-23 |
| DrainedPoolLV | Las Venturas | radio | Playback FM | 11-23 |
| MarinaCourier | Los Santos | radio | WCTR | 8-22 |
| CostumeHouseLS | Los Santos | radio | K-DST | 9-18 |
| BarnDance | Flint County | radio | K-Rose | 18-1 |
| ShermanDam | Sherman Dam | radio | WCTR | 6-20 |
| PostOfficeDesert | Las Payasadas | radio | K-Rose | 8-18 |
| CoastWatch | Flint County | radio | WCTR | 6-23 |
| Moonshiner | Shady Creeks | radio | K-Rose | 7-23 |
| TramDepotSF | San Fierro | radio | Bounce FM | 7-18 |
| PosterPrintSF | San Fierro | radio | Radio X | 9-20 |
| CourierSF | San Fierro | radio | Playback FM | 7-20 |
| CandlesSF | San Fierro | record player | K-Jah West | 11-21 |
| PinballHospitalLV | Las Venturas | radio | SF-UR | 10-20 |
| PlaneHome | Verdant Meadows | radio | CSR 103.9 | 8-22 |
| RoadsideWonder | Tierra Robada | radio | CSR 103.9 | 9-19 |
| IceFactoryDesert | Bone County | radio | Master Sounds 98.3 | 8-20 |
| BigLaundryLV | Las Venturas | radio | Radio Los Santos | 0-24 |
| MushroomFarm | Hampton Barns | radio | Master Sounds 98.3 | 7-22 |
| DockersClubLS | Los Santos | radio | Master Sounds 98.3 | 9-23 |
| PotteryKiln | Flint County | radio | K-DST | 9-18 |
| CarouselBarn | Red County | radio | K-DST | 17-23 |
| ParadeFloats | Los Santos | radio | Radio Los Santos | 9-22 |
| BallroomLS | Los Santos (Jefferson) | record player | K-Rose | 14-20 |
| SkyKitchenLS | Los Santos | radio | CSR 103.9 | 5-22 |
| FossilShed | Bone County | radio | K-DST | 7-22 |
| FarmBoneCounty | Bone County | radio | K-Rose | by hand |
| BoardShaperLS | Los Santos (East Beach) | radio | K-DST | 8-19 |
| ComicsLS | Los Santos | radio | Radio X | 10-20 |
| RadioHamLS | Los Santos (RadioHamLS) | radio | WCTR | by hand |
| CanalHouseLS | Los Santos | radio | K-Jah West | 8-22 |
| TrumpeterLS | Los Santos (TrumpeterLS) | record player | Master Sounds 98.3 | 9-23 |

A machine that works and a part of it that turns. Both keep the same hours:

```python
import moving, music
moving.turn(p, blade, 'x', 1300, hours=(7, 12, 13, 17))      # blade: a thing from p.make with its origin in the axis
music.machine(p, 'saw', point, hours=(7, 12, 13, 17), volume=0.45, reach=24)
```

- `moving.turn` is also for a fan under the ceiling (axis `z`, about 200) and the pole of a barber (axis `z`, about 90).

People who live or work there, without customers. `places/farm_fern_ridge.py` and `places/sawmill_angel_pine.py` are the examples:

```python
import life
h = life.Home(p)
h.point('street', 0.8, -4.6, F)            # the last point before the pavement
h.point('hall', 0.8, -2.5, F)
h.link('street', 'hall')                   # people walk straight between linked points
h.spot('couch', 'hall', (0.07, -0.95), (1, 0), 'sit', F, up=0.13)   # where the body is, and the way it looks
h.away(0.8, -12, 0)                        # where people come from, out of sight
h.person(158, 'man', {7: 'out', 18: 'couch'})   # from which hour he is where
```

- The actions are in the table `ACTIONS` of `room-life/life.c`. At most 4 people, 16 spots and 40 points.
- Such a place has no `[Crowd.]`, or the same people are there twice.
- For a place with a seller, use `[Shop.]`. The check says when a way is blocked, when one leg takes more than 20 s (the game then moves the person at once), and when an exit is visible from inside (customers appear there).

## What earlier authors learned

- Run `python kit/audit.py` early: occluders of the game stand inside ordinary buildings, above all in cities. `NoOccluder=` removes one, but look at its size first, because it may also hide what is behind it.
- Look at every side of the building for painted windows and doors, not only at the front. One model can hold a whole block with flats above: cut only your own part. Fronts often have a dark false tunnel behind the door.
- Streets slope. Measure the pavement at each door. A step is at most 0.25 m high.
- A part added to the building with a texture from our own archive renders white. Use a texture that the building has, or put the part in your own model.
- The game picks things up through walls within 1.342 m. Keep CJ at least 1.9 m from every pickup outside (places/station_flint.py).
- Furniture that a script of the game uses (pool tables, arcade and vending machines) stays its own object.
- In a city, at most 12,000 triangles and 120 draw calls, because the game draws more around it.
- Shelves: choose goods that fit the shop ('soup', 'preserves', 'paper', 'cleaning', 'tools', 'paint', 'bread', 'sweets'), not the red and orange packets.
- Your place looks as if it had always been in the game: it fits its building, its neighbourhood and 1992, with the textures and furniture of the game. A building is what it looks like: a barn is a barn with hay, animals, tools or a tractor, never a carousel with a story that explains it. A poor or gang neighbourhood gets what belongs there: family homes, a corner shop, a liquor store, a barber, a church, a laundromat. The people come from that area too: no farmers in Los Santos. Look at the pictures of the ones of the same kind first (`out/<Place>/progress.png`). The quality to reach: BarberQuebrados, RestaurantBarrancas, PizzaPalomino, LilProbeInn.
- Doors open at least 80 degrees to BOTH sides. It is proven that CJ can push a door and cannot pull it, so a door that opens to one side only locks him in. Look at the swings with `python kit/swings.py <file without .py>`: an open leaf hits nothing. When it hits something, move or shorten the obstacle, use a narrower leaf, set the door deeper into the wall, or use a double door, but do not limit it to one side. Use `scene.picture(..., swings=p)` in your own views.
- A large place is mostly one large thing (a fire engine, a telescope, a stair) with people around it, not a hall with furniture at the walls. Up to 18,000 triangles with two floors or a cellar.
- Exits of customers are out of sight from the room, and each leg of their way is shorter than 25 m. Two people never do the same.

## Finished means

- `python places/<file>.py` prints "every check passed", and `python kit/audit.py <file without .py>` has nothing that you cannot explain. Never weaken or skip a check. Use `p.explain` only for something that is really fine.
- `out/<Place>/progress.png` (about 1600 x 900) shows the present state. Save it as soon as a room stands in the building, and after every visible step.

## Limits

- Write only your place file and `out/<Place>/`, with temporary scripts in `out/<Place>/tmp/`. Others work on other places and on the kit at the same time. When a run fails inside the kit, wait a little and try again before you report it.
- Only read from the game folder `C:/Path/To/Builds`. Never start or stop the game, never install anything, never open windows, no git commits, no downloads.
- Give every command an end (`timeout 110`), and run one heavy command at a time. Do not start other agents.

## Report

Short: what the original has and how each thing still works. What you built, its size, and how the rooms are placed. Each door and where it leads. Where people stand and sit. What is proven and what is not. What the checks and the audit printed. What is not perfect in the pictures. New problems with their solution.
