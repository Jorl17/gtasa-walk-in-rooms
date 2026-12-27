#include "passer.h"
#include "errand.h"
#include "owner.h"
#include "person.h"
#include "room.h"
#include "settings.h"
#include <math.h>

#define NEAR_POINT 10.0f /* metres from the point before the door */
#define KIND_AT 0x598    /* 4 for a man, 5 for a woman */

#define MOST_FORMER 32
static int g_former[MOST_FORMER], g_next_former; /* handles of the guests who left last */

static int g_one_in; /* one in this many guests who come is a passer-by, when there is one at the door. 0: none */

void read_passers(const char *path) { g_one_in = read_number("General", "Passers", 0, path); }

int passer_now(void) { return g_one_in > 0 && rand() % g_one_in == 0; }

static int was_guest(int handle) {
    for (int i = 0; i < MOST_FORMER; i++)
        if (g_former[i] == handle) return 1;
    return 0;
}

void become_passer(int handle) {
    command(TASK_WANDER_STANDARD, "i", handle);
    free_person(handle);
    let_go(handle);
    g_former[g_next_former] = handle;
    g_next_former = (g_next_former + 1) % MOST_FORMER;
}

static int model_of(const uint8_t *body) { return *(const int16_t *)(const void *)(body + MODEL_AT); }

int find_passer_by(const Point *point, int *model) {
    const Pool *pool = people();
    for (int i = 0; pool && i < pool->size; i++) {
        uint8_t *body = pool->things + (uint32_t)i * PERSON_SIZE;
        if (pool->flags[i] & 0x80 || !is_passer_by(body)) continue;
        const Point *at = position_of(body);
        if (hypotf(at->x - point->x, at->y - point->y) > NEAR_POINT || fabsf(at->z - point->z) > 2 || in_any_place_room(at)) continue;
        int handle = i << 8 | pool->flags[i];
        /* Somebody whom the game or another mod has given a task of its own, for example a customer of Open San Andreas, stays theirs. */
        if (was_guest(handle) || has_own_task(body) || owner_of(handle) != NOBODY || !street_is_free(at, point)) continue;
        *model = model_of(body);
        return handle;
    }
    return 0;
}

int take_passer_by(int handle, int *type) {
    uint8_t *body = body_of(handle);
    if (!body || !take_person(handle, PLACE_OWNS)) return 0;
    make_script_char(body);
    *type = *(const int *)(const void *)(body + KIND_AT);
    command(CLEAR_CHAR_TASKS, "i", handle);
    return 1;
}
