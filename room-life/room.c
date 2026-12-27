#include "room.h"
#include "settings.h"
#include <math.h>
#include <stdio.h>

#define BESIDE 0.3f  /* metres beside a door or window that we count as part of it */
#define BEFORE 0.6f  /* metres before the wall, so that a frame or a sill does not end the look */

static const PlaceRoom *g_rooms; /* a list, each room `next` further than the one before */

void add_place_room(PlaceRoom *room) {
    room->next = g_rooms;
    g_rooms = room;
}

int in_place_room(const PlaceRoom *r, const Point *at, float margin) {
    float x = at->x - r->middle.x, y = at->y - r->middle.y;
    return fabsf(x * r->cosine + y * r->sine) < r->half_width + margin && fabsf(y * r->cosine - x * r->sine) < r->half_depth + margin
        && at->z > r->low - margin && at->z < r->high + margin;
}

int in_any_place_room(const Point *at) {
    for (const PlaceRoom *room = g_rooms; room; room = room->next)
        if (in_place_room(room, at, 0)) return 1;
    return 0;
}

/* Many windows are solid for the game, so that CJ does not walk through them, and clear_view stops there. So we also test whether the look
 * goes through a door or window, from outside or from inside, and whether the way up to that is clear. A shut door counts as open. */
static int seen_through_opening(const PlaceRoom *r, const Point *from, const Point *to) {
    for (int i = 0; i < r->opening_count; i++) {
        const Opening *o = &r->openings[i];
        float before = (from->x - o->x) * o->out_x + (from->y - o->y) * o->out_y, behind = (to->x - o->x) * o->out_x + (to->y - o->y) * o->out_y;
        if (before < -o->depth) { /* the camera is inside: measure from the inner side of the wall */
            before = -before - o->depth;
            behind = -behind - o->depth;
        }
        if (before <= 0 || behind >= 0) continue;
        float part = before / (before - behind), x = from->x + (to->x - from->x) * part - o->x, y = from->y + (to->y - from->y) * part - o->y;
        if (fabsf(x * o->out_y - y * o->out_x) > o->half_width + BESIDE) continue;
        part = fmaxf((before - BEFORE) / (before - behind), 0);
        const Point end = {from->x + (to->x - from->x) * part, from->y + (to->y - from->y) * part, from->z + (to->z - from->z) * part};
        if (clear_view(from, &end)) return 1;
    }
    return 0;
}

int visible(const Point *at) {
    const float heights[] = {0.7f, 0.3f, -0.1f, -0.5f}; /* of the head, the chest, the hips and the legs */
    const Point *eye = camera_position();
    if (!command(IS_POINT_ON_SCREEN, "ffff", (double)at->x, (double)at->y, (double)at->z, 1.5)) return 0;
    for (int i = 0; i < 4; i++)
        if (clear_view(eye, &(Point){at->x, at->y, at->z + heights[i]})) return 1;
    for (const PlaceRoom *room = g_rooms; room; room = room->next) {
        if (!in_place_room(room, at, 0.5f) && !in_place_room(room, eye, 0.5f)) continue;
        for (int i = 0; i < 4; i++)
            if (seen_through_opening(room, eye, &(Point){at->x, at->y, at->z + heights[i]})) return 1;
    }
    return 0;
}

const char *read_place_room(const char *path, const char *section, PlaceRoom *r) {
    char line[160], name[24];
    float turned;
    read_setting(section, "Room", "", line, sizeof line, path);
    if (sscanf(line, "%f , %f , %f , %f , %f , %f , %f", &r->middle.x, &r->middle.y, &turned, &r->half_width, &r->half_depth, &r->low, &r->high) != 7) return "Room";
    r->middle.z = (r->low + r->high) / 2;
    r->cosine = cosf(turned * 0.0174532925f);
    r->sine = sinf(turned * 0.0174532925f);
    for (;;) {
        snprintf(name, sizeof name, "Opening%d", r->opening_count + 1);
        if (!read_setting(section, name, "", line, sizeof line, path)) return r->opening_count ? NULL : "Opening";
        if (r->opening_count == MOST_OPENINGS) return "Opening";
        Opening *o = &r->openings[r->opening_count++];
        if (sscanf(line, "%f , %f , %f , %f , %f , %f", &o->x, &o->y, &o->out_x, &o->out_y, &o->half_width, &o->depth) != 6) return "Opening";
    }
}
