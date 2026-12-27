#ifndef PLACE_H
#define PLACE_H
#include "choice.h"
#include "errand.h"
#include "room.h"
#include "visit.h"

/* A place with staff and guests (crowd.c), and what each of them does (visitor.c). */

#define MOST_IN_PLACE 12
#define MOST_ARRIVALS 6
#define MOST_FILES 20

typedef struct { const char *file, *name; } MotionName;

typedef enum {
    ABSENT,      /* nobody is in this place of the list */
    STAYING,     /* at his spot from the settings, as somebody who never walks in or out */
    COMING,      /* from the street to his first thing */
    MOVING_ON,   /* to the next thing */
    TURNING,     /* to the thing, or to somebody */
    SITTING_DOWN,
    USING,
    STANDING_UP,
    TALKING,
    LEAVING,     /* to the street, where he becomes a passer-by */
    SERVING,     /* who works there, for a guest at the counter */
    WATCHING_CJ, /* who works there, while CJ stands at the counter */
    BACK_TO_WORK /* who works there, to his work */
} Doing;

typedef struct {
    int model, type, is_clerk;
    Point at;                  /* the middle of the body. kit/guests.py measures it. */
    int is_held;
    float heading;
    char file[16], motion[24]; /* empty: he only stands */
    int handle, health;
    int gone;                  /* dead or fled, until CJ comes back */
    int wanted;
    uint32_t next_look, hands_down, next_change;
    int family, tries;         /* in FAMILIES, or -1 */
    MotionName now;            /* what he does now. name NULL: he only stands */
    Errand errand;
    int is_staff;
    Doing doing;
    int stop, use, actions;    /* the stop that he uses or goes to, what he does there, and how many things he has done */
    int last_clip, in_first, in_last;
    Point path[MOST_PATH];
    int path_count, step;
    float best;
    uint32_t moved, since, until, clip_ends;
    Mind mind;
    Point seat;                /* where we hold him while he sits */
    int seated;
    int partner, talks, speaks; /* the guest number + 1 of who he talks with, turns that are left, whether he talks now */
    int serves;                /* who works there: the guest number + 1 of whom he serves */
    int is_out;                /* nobody is here until the next visit */
    int next_model;            /* who comes in next. 0: not chosen yet */
    int was_passer;            /* he walked past on the pavement before he came in */
    int done;                  /* he would go, but cannot walk away from his seat: he disappears where nobody sees it */
    Doing after;               /* what he does when he has got up */
    float lift;                /* metres that we lower him while he gets up */
    Point getting_up;          /* where he stands when he has got up */
    float heading_up;          /* and the way he looks then */
    uint32_t next_visit;
} Guest;

typedef struct {
    Point at;                  /* the middle of the body */
    int handle, health;        /* of the person whom we hold there */
} Chair;

typedef struct {
    char name[8];
    int size;                  /* how many people it makes */
    Point spots[MOST_IN_PLACE];
    int spot_count, may_run;
    Chair chairs[MOST_IN_PLACE];
    int chair_count;
    int expected;              /* people that other_people has not found yet */
    uint32_t next_look;
} OwnScript;

typedef struct {
    char name[32];
    PlaceRoom room;
    Guest guests[MOST_IN_PLACE]; /* first those who work here */
    int guest_count, has_animations;
    int kind, staff, is_lonely; /* kind 0: all guests are there at any hour */
    OwnScript script;          /* size 0: none */
    Point shop, door;          /* the middle, and the point before the door */
    float pick_radius;         /* how far from the door Open San Andreas takes passers-by. 0: no shop */
    Point arrivals[MOST_ARRIVALS]; /* where we bring somebody */
    int arrival_count;
    uint32_t next_passer, next_arrival, in_reach_since;
    Point counter;
    int sellers;               /* people that Open San Andreas shows here */
    float around;              /* metres from the middle of the room. When CJ is farther away, he has nothing to do with the place. */
    float away;                /* metres, how important the place is now */
    Ways *ways;
    const char *files[MOST_FILES]; /* animation files of the things here */
    int file_count;
} Place;

/* crowd.c */
Place *crowd_places(int *count);
float busy_now(const Place *p);

/* visitor.c */
void read_visits(const char *path);
void start_guest(Place *p, Guest *g);           /* he has just appeared at his spot */
void appear_at_stop(Place *p, Guest *g, int stop, int use);
/* A free stop and what he does there, or -1. walking: one that he can walk to from the street. */
int choose_first(Place *p, Guest *g, int walking, int *use);
int come_in(Place *p, Guest *g);                /* a visitor comes from the street. Returns 1 when he exists now. */
void update_guest(Place *p, Guest *g);
void move_on_seat(const Place *p, Guest *g);    /* in each frame, for somebody on a seat */
void drop_guest(Place *p, Guest *g);           /* he is gone or deleted: free his stop and whom he talked with */
/* Who comes next: somebody of the same sex who is a guest in this part of the map, so that the faces change. Nobody looks like somebody else
 * who is here now. Returns 0 when we find nobody. */
int new_model(const Place *here, const Guest *g);
int is_twin(const Place *p, const Guest *g, int model); /* whether somebody else who is here looks like this */
int has_street(const Place *p);
int can_come_in(const Place *p);                /* there is a street, and perhaps a way from it to one of the things */
const char *what_he_does(const Place *p, const Guest *g); /* for the log and the tests */
void add_place_files(Place *p);
#endif
