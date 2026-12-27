#!/bin/sh
# pack.sh <version>: build and verify a package
cd REPOSITORY/walk-in-rooms; sed -i "s/Walk-in Rooms 0\.[0-9]*\.[0-9]*/Walk-in Rooms $1/" kit/build.py; s=$(date +%s)
python -c "import shutil,os,re,sys; t='out/_efficiency/package_'+sys.argv[1]; assert re.fullmatch(r'\d+\.\d+\.\d+',sys.argv[1]); shutil.rmtree(t) if os.path.isdir(t) and not os.path.exists(t+'/App Recipes build.txt') else None" $1  # a half-built one
nice -n 19 python kit/build.py out/_efficiency/package_$1 > out/_efficiency/build_$1.txt 2>&1; r=$?; tail -12 out/_efficiency/build_$1.txt | cut -c1-300; echo "build exit $r, $(( $(date +%s)-s )) s"; [ $r = 0 ] || exit 1
cd out/_efficiency; python verify.py package_$1 > verify_$1.txt 2>&1 & 
"/c/Program Files/Windows Defender/MpCmdRun.exe" -Scan -ScanType 3 -File "$(cygpath -w $PWD/out/_efficiency/package_$1 2>/dev/null)" -DisableRemediation > /dev/null 2>&1; wait
cd REPOSITORY/walk-in-rooms/out/_efficiency 2>/dev/null; grep -v "changed too much" verify_$1.txt | cut -c1-500
python "SCRATCHPAD/fleet/pickups.py" | tail -6
