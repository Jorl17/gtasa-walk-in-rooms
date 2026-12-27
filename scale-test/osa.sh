#!/bin/sh
# Run osa_reading.exe without a window: osa.sh <places> [INI file of Open San Andreas or -] [add-on]
# The folder n<places> must have the settings of synth.py.
SP=${WORK:?set WORK to a folder for temporary files}; W=${WORK:?set WORK to a folder for temporary files}
cd $SP/scale && timeout 60 $SP/sa110/hidden.exe $W/scale/out.txt "$W/scale/osa_reading.exe $W/scale/osa/OSAScripts.asi ${2:--} $W/scale/n$1/OSAAddon.ini $3"
cat out.txt
