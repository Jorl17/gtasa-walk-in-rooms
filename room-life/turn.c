/* Things that turn: the blade of a saw, a fan under the ceiling, the pole of a barber. Each one is a model of its own on the map. */

#include "turn.h"
#include "game.h"
#include "settings.h"
#include <math.h>
#include <stdio.h>
#include <string.h>

#define SEEN_FROM 40.0f       /* metres */
#define SEARCH_MS 1000        /* how often we look for a thing that is not loaded */
#define SECONDS_TO_FULL 2.5f  /* a machine starts and stops slowly */

typedef struct {
    int model, axis;
    Point at;
    float speed; /* degrees in a second */
    Times times;
    float now, angle; /* now: the present speed */
    uint8_t *thing;
    uint32_t searched;
} Turn;
static Turn *g_turns;
static int g_turn_count;

int turn_count(void) { return g_turn_count; }

static void update_turn(Turn *t, float seconds) {
    float goal = in_times(&t->times) ? t->speed : 0, step = fabsf(t->speed) * seconds / SECONDS_TO_FULL;
    t->now = fabsf(goal - t->now) <= step ? goal : t->now + (goal > t->now ? step : -step);
    if (t->thing && !is_building(t->thing, t->model, &t->at)) t->thing = NULL;
    if (!t->thing && game_time() - t->searched > SEARCH_MS) {
        t->searched = game_time();
        t->thing = find_building(t->model, &t->at);
        if (t->thing) t->now = goal; /* it runs already when CJ comes */
    }
    if (!t->thing || t->now == 0) return;
    t->angle = remainderf(t->angle + t->now * seconds, 360);
    turn_thing(t->thing, t->axis, t->angle);
}

void update_turns(float seconds) {
    for (int i = 0; i < g_turn_count; i++)
        if (distance(camera_position(), &g_turns[i].at) < SEEN_FROM) update_turn(&g_turns[i], seconds);
}

void read_turns(const char *path) {
    char section[16], line[160];
    int last = last_section(path, "Turn");
    g_turn_count = 0;
    g_turns = new_list(last, sizeof *g_turns);
    for (int i = 1; i <= last; i++) {
        Turn t = {.angle = 0};
        char axis = 0;
        snprintf(section, sizeof section, "Turn%d", i);
        t.model = read_number(section, "Model", 0, path);
        if (!t.model) continue;
        read_setting(section, "Point", "", line, sizeof line, path);
        int ok = sscanf(line, "%f , %f , %f", &t.at.x, &t.at.y, &t.at.z) == 3;
        read_setting(section, "Turn", "", line, sizeof line, path);
        ok &= sscanf(line, "%c , %f", &axis, &t.speed) == 2 && axis >= 'x' && axis <= 'z' && t.speed != 0;
        t.axis = axis - 'x';
        read_setting(section, "Hours", "", line, sizeof line, path);
        ok &= read_times(line, &t.times);
        if (ok) g_turns[g_turn_count++] = t;
        else log_line("We cannot read [%s].", section);
    }
}
