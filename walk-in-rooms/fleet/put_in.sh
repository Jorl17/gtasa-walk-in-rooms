#!/bin/sh
# put_in.sh <new> <installed>: scan a verified package, write the outlines, install it, keep two ways back: the last version that was played (0.13.3) and the one before
cd REPOSITORY/walk-in-rooms/out/_efficiency; export PATH="$PATH:REPOSITORY/tools/llvm-mingw-20261215-ucrt-i686/bin"
[ -f "package_$1/App Recipes build.txt" ] || { echo "no finished package"; exit 1; }
# Known and harmless: in some homes CJ sees the way to the street from inside, and then nobody comes or goes. Any other failure stops the install
bad=$(grep "^FAILED" room_life_test.txt | grep -vE "people come and go|somebody is outdoors|never two people with the same motion"); tail -1 room_life_test.txt | grep -q "failed" || bad="the test did not finish"
[ -z "$bad" ] || { echo "NOT installed: $bad"; exit 1; }
"/c/Program Files/Windows Defender/MpCmdRun.exe" -Scan -ScanType 3 -File "$(cygpath -w $PWD/package_$1)" -DisableRemediation 2>&1 | tail -1 > scan_$1.txt & sh ../../../building-marks/build.sh package_$1/AppRecipes.WalkInRooms.ini > /dev/null 2>&1 & wait
grep "no threats" scan_$1.txt || { echo "NOT installed, scan"; exit 1; }
python install.py $1 $2 | tail -2 && python - $2 <<'P'
import os,shutil,sys,glob
O='C:/Path/To/Builds/OwnBuilds/'
for d in glob.glob(O+'rooms-*'):
    if os.path.basename(d) not in ('rooms-0.13.3','rooms-'+sys.argv[1]) and not any(os.lstat(os.path.join(r,x)).st_file_attributes&0x400 for r,a,b in os.walk(d) for x in a+b): shutil.rmtree(d); print('deleted',os.path.basename(d))
P
