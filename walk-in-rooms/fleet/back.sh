#!/bin/sh
# back.sh <Place>:<file> ...: give a finished room back to a builder, with the newest kit and everything that its checks find
F="SCRATCHPAD/fleet"; R=REPOSITORY
one(){ n=${1%%:*}; f=${1##*:}; W=$F/$n/walk-in-rooms; cp $R/walk-in-rooms/kit/*.py $R/walk-in-rooms/kit/looks.json $W/kit/; cp $R/walk-in-rooms/{BRIEF.md,SETS.md} $W/; cp $R/room-life/*.c $R/room-life/*.h $F/$n/room-life/
 [ -f $R/walk-in-rooms/places/$f.py ] && cp $R/walk-in-rooms/places/$f.py $W/places/
 echo none > $W/finished.txt; date +%s > $F/$n/start.txt; (cd $W && timeout 110 python places/$f.py > ../strict.txt 2>&1)
 { echo "# places/$f.py goes back to you"; echo; echo "The room is good, but the checks are stricter now. Correct what they find, and keep the rest as it is:"; grep -vE '^(note|explained|ped|every check)|walk-in-rooms.kit' $F/$n/strict.txt | sort -u
   echo; echo "- SETS.md has new lamps, ceilings, walls, counters and tills under 'More variety'. Take what fits this place, so that it gets a look of its own."
   echo "- Day plans: the part 'Music and life' of BRIEF.md."; echo "- ce_nitewindows* (the lit windows of a whole village) stays untouched: take out of your file what changes it."
   echo "- Rules, limits and what to answer: TASK.md. New pictures at the end."; } > $W/FIX.md; echo "$n: $(grep -cE '^(alike|floor|garage|seats|cost|life)' $W/FIX.md) to correct"; }
k=0; for a in "$@"; do one $a & k=$((k+1)); [ $((k%3)) = 0 ] && wait; done; wait
