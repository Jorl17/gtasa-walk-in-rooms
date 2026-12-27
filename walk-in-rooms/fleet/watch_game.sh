#!/bin/sh
# watch_game.sh: reads log files only. Prints one line when the game starts, whether our add-ons are on, on a crash, and when the game is closed
M="/c/Path/To/Game/modloader"; P="$M/Proper Shaders/ProperShaders.log"; up=0; crash=0; n=0; quiet=0
while :; do
  if tasklist //fi "imagename eq gta_sa.exe" //nh 2>/dev/null | grep -qi gta_sa; then
    if [ $up = 0 ]; then up=1; n=0; crash=0; echo "game started"; fi
    n=$((n+1))
    if [ $n = 6 ]; then echo "shader guard: $(tail -1 "$M/App Recipes Shader Guard/apprecipes.shaderguard.log" 2>/dev/null || tail -1 "$M/App Recipes Shader Guard/"*.log)"; grep -m1 "2\.2\.1\." "$M/Aleks DualSense SA/Aleks.DualSense.SA.log" | cut -c1-120; tail -1 "$M/App Recipes Walk-in Rooms/apprecipes.walkinrooms.log" | cut -c1-160; fi
    if [ $crash = 0 ] && [ $n -gt 3 ] && grep -aq "Exception 0x" "$P" 2>/dev/null; then crash=1; echo "CRASH: $(grep -a 'Exception 0x' "$P" | tail -1 | cut -c1-260)"; fi
  elif [ $up = 1 ]; then up=0; echo "game closed: $(grep -ac 'a frame took' "$M/App Recipes Recorder/pauses.txt") long frames recorded"; fi
  sleep 10
done
