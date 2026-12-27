#!/bin/sh
# Builds AppRecipes.RoomLife.asi and its tests. The compilers of llvm-mingw must be in PATH.
set -e
cd "$(dirname "$0")"
i686-w64-mingw32-clang -O2 -Wall -Wextra -Werror -shared -static -s -o AppRecipes.RoomLife.asi room_life.c game.c music.c life.c crowd.c visitor.c visit.c things.c choice.c owner.c passer.c errand.c person.c room.c settings.c film.c turn.c sample.c times.c -lm
i686-w64-mingw32-clang -O1 -Wall -Wextra -static -o test_room_life.exe test_room_life.c -lm
i686-w64-mingw32-clang -O1 -Wall -Wextra -static -Wl,--image-base,0x200000 -Wl,--disable-dynamicbase -o test_commands.exe test_commands.c times.c -lm
i686-w64-mingw32-clang -O3 -ffast-math -Wall -Wextra -static -o test_crowd.exe test_crowd.c -lm
i686-w64-mingw32-clang -O1 -Wall -Wextra -static -o test_bass.exe test_bass.c -lm
