#!/bin/sh
# Walk CJ through Angel Pine with test_crowd.exe of room-life:  crowd.sh <test_crowd.exe> <settings file> <output>
W=${WORK:?set WORK to a folder for temporary files}
export ROOM_LOG=1
timeout 60 $W/sa110/hidden.exe $3 "$1 $2 $W/rlife $W/rlife/way.txt $W/rlife/way_back.txt $W/rlife/way_street.txt"
