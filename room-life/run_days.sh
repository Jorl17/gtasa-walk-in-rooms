#!/bin/sh
# Simulates a day in each of these places, one after the other and at low priority.
#     sh run_days.sh <settings file> <place> ...
cd "$(dirname "$0")"
W=$(pwd -W) settings=$1
shift
mkdir -p days
for place; do
    nice -n 19 ../tools/hidden.exe days/result.txt "$W/test_crowd.exe $settings $W/town --day $W/days $place" > days/run.txt
    grep -v "places with" days/result.txt
    grep -q "exit code 259" days/run.txt && echo "stopped before the end: $place"
done
