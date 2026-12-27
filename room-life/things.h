#ifndef THINGS_H
#define THINGS_H
#include "game.h"

/* The kinds of things in a room, and what people do there with the animations of the game. */

typedef enum {
    NO_THING, COUNTER, SHELF, TABLE_CHAIR, BAR, MACHINE, BENCH, WINDOW, BOARD, TELEPHONE, BED, WORKBENCH, TILL, WALL, FLOOR, DISPLAY, KIND_COUNT
} Kind;
extern const char *const KIND_NAMES[KIND_COUNT];

/* What a person wants. Each one grows at his own speed, and a use of a thing satisfies some. */
typedef enum { HUNGER, THIRST, REST, CURIOUS, COMPANY, BUSINESS, NEED_COUNT } Need;

/* One animation. ms: its length in the .ifp file. moves: 1 when the body ends away from where it started. tools_py/ifp.py --check
 * things.c compares both with the files of the game. hips, ahead: for somebody on a seat, where the hips are from the place that the
 * game keeps for him, in metres. */
typedef struct { const char *file, *name; int ms, moves; float hips, ahead; } Clip;

#define MOST_LOOPS 4
typedef struct {
    const char *name;     /* what he does, for the log */
    Kind kind;
    int staff;            /* 1: only those who work there, 0: only guests, -1: both */
    Clip first, last;     /* once before and after the loops. name NULL: none */
    Clip loops[MOST_LOOPS];
    int least, most;      /* seconds of the game */
    float gives[NEED_COUNT];
    int serve;            /* the staff behind the counter turns to him and serves */
} Use;

extern const Use USES[];
extern const int USE_COUNT;
/* How somebody gets onto a seat and off it again. in: from where he stands, `behind` metres behind the seat as he sits there (negative: in
 * front of it), to the seat. out: back from the seat to `behind_out` metres behind it, where he stands turned by `turned` degrees. hips:
 * where the hips are at the end of `in`, from the place of the person. */
typedef struct { Clip in, out; float behind, behind_out, turned; } SeatWay;
const SeatWay *seat_way(const char *motion); /* NULL for a seat on which we do not know how to sit down */
extern const Clip TALK_CLIPS[], LISTEN_CLIPS[], END_TALK_CLIPS[];
extern const int TALK_COUNT, LISTEN_COUNT, END_TALK_COUNT;
extern const Clip SERVE_CLIPS[];
extern const Clip WOMEN_CLIPS[][2];
extern const int WOMEN_COUNT;
extern const int SERVE_COUNT;

/* The kind of thing at the spot of a guest of the settings, from his animation. seated: he sits there. */
Kind kind_of_motion(const char *file, const char *motion, int seated);
int is_staff_motion(const char *motion);
/* The uses of a kind for guests (staff 0) or for those who work there (staff 1). Returns how many, at most `most`. */
int uses_of(Kind kind, int staff, int *found, int most);
/* The seat offsets of an animation that the game files say for somebody on a seat, or 0 when it is no seated one. */
int seat_offset(const char *file, const char *motion, float *hips, float *ahead);
const Clip *for_person(const Clip *c, int woman); /* the clip for a woman, where the game has one */
/* spot_file: the animation file of the guest whose spot it is. bar: the place is one where people drink. */
int use_fits(int use, const char *spot_file, int bar);
#endif
