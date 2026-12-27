#ifndef ERRAND_H
#define ERRAND_H
#include "game.h"

/* Something to do for people who stand in a room: walk a few steps, do something there, go on to the next point, and come back in the end. */

typedef struct {
    enum { NO_ERRAND, GOING, WORKING, COMING_BACK, TURNING_BACK } stage;
    Point home, goal;
    float heading, best;   /* best: the shortest distance to the goal until now */
    const char *file, *motion; /* what he does there */
    int stops, tries;      /* how many points he still goes to after this one, and how many directions he has tried for the next */
    uint32_t since, until;
} Errand;

#define ERRAND_ANIMATIONS "CARRY" /* both must be loaded before start_errand */
#define KNEELING_ANIMATIONS "COP_AMBIENT"

void read_errands(const char *path);
/* Try one direction from where he stands. Returns 0 when nothing is there for him, and then he has not moved. */
int start_errand(Errand *e, int handle, float heading);
/* Returns 1 until he is back and looks in his old direction. */
int update_errand(Errand *e, int handle);

/* Tests of the world for people who walk. Points are the middle of a body, 1 m above the floor. */
int way_is_free(const Point *from, const Point *to);    /* a room: the same floor all the way, and nothing in the way of a body */
int street_is_free(const Point *from, const Point *to); /* outdoors: the floor may slope */
int somebody_on_way(const Point *from, const Point *to, const uint8_t *me);
int body_fits(const Point *at);
#endif
