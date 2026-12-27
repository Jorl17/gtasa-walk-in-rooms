#!/bin/sh
# calm.sh <Place>:<file> "<what is too loud>": give a room back to a builder to tone it down
F="SCRATCHPAD/fleet"; n=${1%%:*}; f=${1##*:}; sh $F/back.sh $1; cat > $F/$n/walk-in-rooms/FIX.md <<T
# places/$f.py goes back to you: calmer, please

The room is well built, but it is louder than the game. It has to look as if Rockstar had made it in 2004 for a San Andreas of 1992: worn, plain, a little
faded, with textures and furniture of the game, in a building and a neighbourhood where such a place would be. Look at real interiors of the game first
(kit/scene.py draws them) and at out/ of the examples in BRIEF.md.

Too loud here: $2

Change colours, surfaces and the number of things that call for attention. Keep the plan, the doors, the ways, the people and what the place is. Nothing new and
striking in exchange. Limits and what to answer: TASK.md. The check has to pass, and the pictures are new at the end.
T
