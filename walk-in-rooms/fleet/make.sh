#!/bin/sh
# make.sh <PlaceName> <file name> <map model> <x> <y> <first number> <village>: an own copy of the kit with the task for one room
S="SCRATCHPAD"; F=$S/fleet; R=REPOSITORY; D=$F/$1
mkdir -p "$D/walk-in-rooms/out" "$D/walk-in-rooms/places" "$D/room-addon" "$D/room-life"
cp -r $R/walk-in-rooms/kit $R/walk-in-rooms/BRIEF.md $R/walk-in-rooms/SETS.md $R/walk-in-rooms/finished.txt "$D/walk-in-rooms/"; cp $F/_base/TAKEN.txt $F/_base/BUILT.txt "$D/walk-in-rooms/"
cp $R/walk-in-rooms/places/plate_works_lv.py $R/walk-in-rooms/places/shop2_dillimore.py $R/walk-in-rooms/places/map_maker_sf.py $S/ag/walk-in-rooms/places/village_dillimore.py "$D/walk-in-rooms/places/"
cp $R/room-addon/room_addon.c $R/room-addon/AppRecipes.WalkInRooms.asi "$D/room-addon/"; cp $R/room-life/AppRecipes.RoomLife.asi $R/room-life/*.c $R/room-life/*.h "$D/room-life/"
cat > "$D/walk-in-rooms/TASK.md" <<T
# Task: one walk-in room in $7

Build ONE walk-in room with this kit in the building \`$3\` at about $4, $5 in $7, San Andreas, 1992. Read BRIEF.md, then SETS.md, then
places/village_dillimore.py (a bakery) as a complete example. TAKEN.txt has the places that exist: not the same kind of place as next door. BUILT.txt has what is being built beside you.
- WHAT IT IS: ${8:-choose the most ordinary thing that fits the building, its sign and the people who live around it}.
- WHAT COUNTS, in this order: 1. It belongs there: this building, this neighbourhood, San Andreas in 1992, the world and the story of the game. 2. It looks as if
  Rockstar had made it: the textures, colours and furniture of the game first, worn and plain. 3. It makes sense as a place where people live or work. Only then comes
  variety. An ordinary room that fits is better than a striking one. No theme-park rooms, no loud colours without a reason, no curiosities for their own sake.
  A joke is not needed. If there is one, it is as dry and small as in the game.
- Write \`places/$2.py\` with \`p = Place('$1', '$3', ($4, $5), $6, shared=True)\` (shared=True only when the building has several units or the model
  is on the map more than once; see BRIEF.md). Model numbers $6 to $(( $6 + 19 )). Model names at most 19 letters.
- Look at the building from all sides first and choose what fits its outside, its sign and its size: a shop, a workshop, an office, a home, a club room.
  Real doors and windows where the outside has painted ones. Not a bakery. No real brands, nothing sexual, nothing that gives away the story of the game.
- It must look used and make sense: chairs face their tables, nothing floats, no empty rooms, clear ways of at least 0.9 m from the door to every other
  door and to everything people go to, no rug that looks like dirt.
- 2 to 4 people who fit the place, as BRIEF.md describes.
- No tree, bush or ground of the map inside the room: MOVE the tree (p.move) when the check finds one. Do not explain such a finding away.
- The floor of the room (F) is at least 4 cm higher than every face of the ground, the pavement and the old building under it, over the whole room: look at
  the highest one, the ground is not flat. Nothing of the map or of the old building may be higher than the floor inside the room (planters, kerbs, steps).
- Run it until it prints "every check passed", then \`kit/audit.py $2\` and \`kit/swings.py $2\`. A note about ways counts as a fault too: correct it.
- Pictures in out/$1: front.png (from the street), above.png (from straight above), inside_1.png, inside_2.png. Look at each and correct what is wrong.

Limits: write only inside this folder. The game is in C:/Path/To/Game: read there if needed, never write, never start or stop it.
No internet, no installs, no git. Run one program at a time, Python always as \`& "HOME\\AppData\\Local\\Programs\\Python\\Python312\\python.exe" <file>\`.
Never start a .py file or a picture by its name alone: Windows then opens a window on the screen, also while somebody plays.

Answer at the end with: what it is, triangles and draw calls, the last lines of the check, and what you are not sure about.
T
date +%s > "$D/start.txt"
