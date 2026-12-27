#ifndef VISIT_H
#define VISIT_H
#include "things.h"

/* The ways of a place: points from the street through a door to the things in the room, and the lines between them on which people
 * walk. Lines from the settings are known to be free: the ways of guests (kit/guests.py), the points and links of a home with the same
 * name (kit/life.py), and the door of a shop with the point before it. Every other line we test once in the world, while CJ is near, and
 * keep the answer. */

#define MOST_NODES 40
#define MOST_THINGS_HERE 24
#define MOST_VERTICES (MOST_NODES + MOST_THINGS_HERE)
#define MOST_PATH 24

typedef struct {
    Point at, stand;   /* at: the place of the person while he uses it. stand: where he walks to, before a seat */
    float heading;
    Kind kind;
    const char *file;  /* the animation file of the guest whose spot it is, or NULL */
    int seated;        /* 1: people walk there and sit down, 2: only who is there when CJ comes sits there */
    float hips, up;    /* seats: the height of the hips in the world, and how much higher or lower he is at the end of sitting down */
    const SeatWay *way; /* seats: how he gets on and off */
    Point off;         /* seats: where he stands when he has got up */
    int guest;         /* whose spot it is in the settings, or -1 for the counter before somebody who works there */
    int staff;         /* who works behind it, or -1 */
    int no_way_in;     /* there is no way from the street to it */
    int taken;         /* the guest number + 1 of who uses it or goes there, 0: free */
} Stop;

typedef struct {
    Point nodes[MOST_NODES];
    uint8_t outside[MOST_NODES]; /* on the street, out of sight: people come from there and go there */
    int node_count;
    Stop stops[MOST_THINGS_HERE];
    int stop_count;
    uint8_t links[MOST_VERTICES][MOST_VERTICES]; /* UNKNOWN, OPEN or SHUT */
    int ready;         /* the stops have their kinds and the counters are found */
    int prepared;      /* stops that prepare_stops has looked at */
    int is_bar;        /* people drink at the counter */
} Ways;

int add_node(Ways *w, const Point *at, int outside); /* returns its number, the number of a node at the same point, or -1 */
void open_link(Ways *w, int a, int b);
void add_guest_way(Ways *w, int stop, const Point *points, int count);
void add_door(Ways *w, const Point *before, const Point *inside);
int add_stop(Ways *w, const Point *at, float heading, const char *file, const char *motion, int held, int guest, int staff);
const char *add_home_ways(Ways *w, const char *path, const char *name); /* the points of the home with this name. Returns an error or NULL */

/* Look at one more thing in the world: its kind, the place before a counter, and whether people can sit down there. The models must be
 * around, so we do this only while CJ is near. Returns 1 when it has tested something. */
int prepare_stops(Ways *w);
int stop_vertex(const Ways *w, int stop);
/* A path from one vertex to another, or to any node outside when `to` is -1. Writes the points after `from`, with the end. Returns how
 * many, 0 when there is none, and -1 while lines still have to be tested. Between two things in the room, nobody goes over the street. */
int find_path(Ways *w, int from, int to, Point *path, int most, int *end);
/* Line tests that we may do now. Each one costs some 60 tests of a line of sight. Only near CJ, where the models are loaded. */
void allow_tests(int count);
int tests_done(void);
float heading_to(const Point *from, const Point *to);
#endif
