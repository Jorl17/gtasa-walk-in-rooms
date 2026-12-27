#!/bin/sh
# next.sh <Place> <file> <model> <x> <y> <number> <village> <style> <kind, for the list>: the folder of the next room, and its line in both lists
F="SCRATCHPAD/fleet"
# Nothing is given out before this check. Argument 10: why a building with points of the game is free
python "$F/gate.py" "$3" "$4" "$5" "${10}" || { echo "NOT given out: $1"; exit 1; }
printf '%s\n' "$7: $9 ($1, being made now)" >> $F/_base/BUILT.txt; printf '%s\n' "$1, $4, $5, $3" >> $F/_base/TAKEN.txt
sh $F/make.sh "$1" "$2" "$3" "$4" "$5" "$6" "$7" "$8"; echo "- Started $1 $6. NEXT number $(( $6 + 20 ))." >> HOME/src/app-recipes/private/status.md; echo "next number $(( $6 + 20 ))"
