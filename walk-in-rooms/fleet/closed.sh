#!/bin/sh
# closed.sh: once the game is closed: Mod Loader stops rescanning during the game, and the recorder also looks at the loading thread
tasklist | grep -qiE '^gta_sa' && { echo "THE GAME RUNS: nothing done"; exit 1; }
M="/c/Path/To/Game/modloader"; C="$M/.data/config.ini"; D="$M/App Recipes Recorder"; S=REPOSITORY/recorder
grep -c "^AutoRefresh *= *true" "$C"; cp "$C" /c/Path/To/Builds/OwnBuilds/modloader-config-before.ini
sed 's/^\(AutoRefresh *= *\)true/\1false/' "$C" > "$C.tmp" && mv -f "$C.tmp" "$C"; cat "$C"
cp "$S/AppRecipes.Recorder.asi" "$D/new.tmp" && mv -f "$D/new.tmp" "$D/AppRecipes.Recorder.asi"
sed 's/Recorder 1\.1\.0/Recorder 1.2.0/' "$D/App Recipes build.txt" > "$D/b.tmp" && mv -f "$D/b.tmp" "$D/App Recipes build.txt"; head -1 "$D/App Recipes build.txt"
A="$M/Aleks DualSense SA"; N=REPOSITORY/aleks-dualsense-sa/Aleks.DualSense.SA.asi
cp "$A/Aleks.DualSense.SA.asi" /c/Path/To/Builds/OwnBuilds/Aleks.DualSense.SA-2.2.1.3.asi
cp "$N" "$A/new.tmp" && mv -f "$A/new.tmp" "$A/Aleks.DualSense.SA.asi"
sed 's/2\.2\.1\.3, our build/2.2.1.4, our build/; s/^Our changes:/Our changes:\n\n- In a plane, a helicopter or a hovercraft, the Modern layouts change no button, so L1 and R1 are the rudders again (2.2.1.4, not committed)./; s/say 2\.2\.1\.3/say 2.2.1.4/' "$A/App Recipes build.txt" > "$A/b.tmp" && mv -f "$A/b.tmp" "$A/App Recipes build.txt"; head -9 "$A/App Recipes build.txt"; cmp "$N" "$A/Aleks.DualSense.SA.asi" && echo "rudders in"
