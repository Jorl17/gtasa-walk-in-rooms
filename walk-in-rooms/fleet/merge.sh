#!/bin/sh
# merge.sh <Place>:<file> ...: checks finished rooms in the main project, three at a time, and adds those that pass to finished.txt
F="SCRATCHPAD/fleet"; cd REPOSITORY/walk-in-rooms; mkdir -p out/_merge
one(){ n=${1%%:*}; f=${1##*:}; cp $F/$n/walk-in-rooms/places/$f.py places/; timeout 110 python places/$f.py > out/_merge/$f.txt 2>&1
 if grep -q 'every check passed' out/_merge/$f.txt; then echo "$n passed"; else echo "$n FAILED"; grep -vE '^note|^explained|^ped|cost|kit' out/_merge/$f.txt | cut -c1-260 | tail -6; fi; }
for a in "$@"; do python $F/station.py ${a%%:*} ${a##*:}; done
k=0; for a in "$@"; do one $a & k=$((k+1)); [ $((k%3)) = 0 ] && wait; done; wait
for a in "$@"; do n=${a%%:*}; grep -q 'every check passed' out/_merge/${a##*:}.txt && ! grep -qx "$n" finished.txt && printf '%s\n' "$n" >> finished.txt; done; tail -c 200 finished.txt | tail -4
