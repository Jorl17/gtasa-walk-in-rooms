# How a builder works on one place

Read BRIEF.md first and do everything it says (it names README.md, METHOD.md, SETS.md and the examples). Your order names the place, its file, its model numbers and the area.

## Choose the building
- Look at the open places with `python spread.py`, and keep the distance that your order names, also to places in `places/` that are not finished.
- No casino, nothing that belongs to one, nothing whose room a mission needs, no building that the game or an installed mod uses for a shop or a home.
- No point of a mission within 30 m of the door (kit/contents.py and main.scm). People keep away during the missions that `h.check()` names (`h.away_during`).
- People of ours have day plans (`life.Home` in kit/life.py, as in places/sound_studio_ls.py). `[Crowd.]` people with fixed points (`Ped1=`) are for guests that stay in one spot, such as an audience: [Room Life](https://github.com/Jorl17/gtasa-walk-in-rooms/tree/main/room-life) creates them unseen, but they have no day. A seller comes only where a shop script needs him.
- When the same model stands on the map more than once, change only yours with a `[Map] Swap`.
- When the building is deeper than you need, close the back with a wall. A small full room is better than a large empty one: nowhere more than about 3 x 3 m bare without a reason.

## Known traps
- Photos of the map need `pictures.photo(..., lod=True)`, otherwise the ground can be white. People in pictures: `film.person` of kit/film.py.
- The till 2771 of the game shows BURGER SHOT: use 2369 or your own.
- Look at goods on shelves from both sides.
- The kit draws textures at 128 pixels in its pictures: judge signs, papers and photos at 512 or more.
- Lamps, pipes and signs hide each other easily: look from the door, from the counter and from every seat.
- One joke at most, one small story that people find only when they look, no real brands, 1992.

## Limits
14,000 triangles on one floor, 18,000 with two floors or a cellar, at most 120 draw calls, few materials, a check run under 60 seconds.

## The computer
Other builders work at the same time and memory is short: one check at a time, no background loops, no sleep loops. Do not start the game or any program that opens a window or makes a sound. The folder of the game is read only. Do not change kit/: report problems of the kit. When the permission system denies a command, do not look for another way: leave it and report it. Temporary files only in `out/<Place>/tmp`. Do not commit, install or download anything.

## Before you report
- The place file prints "every check passed", kit/audit.py and kit/swings.py are clean or explained.
- You have looked at every view in full size and at every seat from straight above, and corrected at least five things that looked wrong.
- `out/<Place>/progress.png` shows the four to six best views, `plan.png` each floor from above with the door circles.
- Do not add the place to finished.txt.

Report briefly: the building and why, what the original has there, what you built, doors, seats and people with points and headings, the numbers, what is proven and what only the game can show, what still is not perfect.
