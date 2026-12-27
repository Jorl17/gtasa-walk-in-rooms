#ifndef CHOICE_H
#define CHOICE_H
#include "things.h"
#include <stdint.h>

/* What somebody does next: a small table of his own. Each need grows at his own speed, his mood makes him stay longer or shorter, and
 * he does not repeat one of his last three actions while he has something else to do. */

#define REMEMBERED 3
typedef struct {
    float need[NEED_COUNT], speed[NEED_COUNT]; /* speed: how much a need grows in an hour of the game */
    float mood;                                /* 0 calm, 1 restless */
    int last[REMEMBERED];                      /* actions, the newest first. -1: none */
    int minute;                                /* of the game, when the needs grew last */
} Mind;

void new_mind(Mind *m);
void grow_needs(Mind *m, int minute);
/* Choose one of `count` actions. gives[i] says what action i satisfies, ids[i] is its number for the memory. Returns the index in the
 * list, or -1 for none. */
int choose_action(const Mind *m, const int *ids, const float (*gives)[NEED_COUNT], int count);
void did_action(Mind *m, int id, const float *gives);
int did_lately(const Mind *m, int id);
/* How long he stays at something that takes from least to most seconds. Restless people stay shorter. */
int stay_seconds(const Mind *m, int least, int most);
/* Whether he goes now: after what he came for, with a chance that grows with his mood and with how much he has done. */
int wants_to_go(const Mind *m, int actions_done);
#endif
