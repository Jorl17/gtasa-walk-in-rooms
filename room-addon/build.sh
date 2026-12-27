#!/bin/sh
# Builds AppRecipes.WalkInRooms.asi and its test. The compilers of llvm-mingw must be in PATH.
set -e
cd "$(dirname "$0")"
i686-w64-mingw32-clang -O2 -Wall -Wextra -Werror -shared -static -s -o AppRecipes.WalkInRooms.asi room_addon.c
i686-w64-mingw32-clang -O1 -Wall -Wextra -static -o test_room_addon.exe test_room_addon.c
i686-w64-mingw32-clang -O1 -Wall -Wextra -static -Wl,--image-base,0x20000000 -Wl,--disable-dynamicbase -o test_exit.exe test_exit.c
i686-w64-mingw32-clang -O1 -Wall -Wextra -static -Wl,--image-base,0x20000000 -Wl,--disable-dynamicbase -o test_zone.exe test_zone.c
