#ifndef ROOM_H
#define ROOM_H
#include "game.h"

/* The rooms of the places, with their doors and windows. */

#define MOST_OPENINGS 96
typedef struct { float x, y, out_x, out_y, half_width, depth; } Opening; /* the point is at the outer side of the wall */
typedef struct PlaceRoom {
    const struct PlaceRoom *next; /* from add_place_room */
    Point middle;
    float cosine, sine, half_width, half_depth, low, high;
    Opening openings[MOST_OPENINGS];
    int opening_count;
} PlaceRoom;

/* Read Room and OpeningN of a section. Returns the first setting that we cannot read, or NULL. */
const char *read_place_room(const char *path, const char *section, PlaceRoom *room);
void add_place_room(PlaceRoom *room); /* so that visible() knows its windows. The room must stay where it is. */
int in_place_room(const PlaceRoom *room, const Point *at, float margin);
int in_any_place_room(const Point *at);

/* Whether the player can see somebody whose body has its middle here. */
int visible(const Point *at);
#endif
