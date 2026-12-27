#include "person.h"
#include "room.h"
#include "settings.h"
#include <string.h>

#define NOISE_RADIUS 25.0f /* metres. People run when CJ shoots this close. */
#define FREE_PEOPLE 25     /* places in the list of the game that we leave to drivers, passers-by and missions */
#define MADE_BY_AT 0x484   /* in a person */
#define BY_A_SCRIPT 2
#define BY_THE_GAME 1
#define KIND_AT 0x598     /* 4 for a man, 5 for a woman, and others for police, gangs and so on */
#define HEALTH_AT 0x540
#define IN_A_CAR_AT 0x46D /* bit 0 */

static int g_most = 15;

void read_people_limit(const char *path) { g_most = read_number("General", "MostPeople", 15, path); }
int most_people(void) { return g_most; }

int is_scripted(const uint8_t *body) { return body[MADE_BY_AT] == BY_A_SCRIPT && position_of((uint8_t *)(uintptr_t)body) != player_position(); }

int is_passer_by(const uint8_t *body) {
    int kind = *(const int *)(const void *)(body + KIND_AT);
    return body[MADE_BY_AT] == BY_THE_GAME && (kind == 4 || kind == 5) && !(body[IN_A_CAR_AT] & 1) && *(const float *)(const void *)(body + HEALTH_AT) >= 1;
}

int people_of_places(int (*from_home)(const uint8_t *)) {
    const Pool *pool = people();
    int n = 0;
    for (int i = 0; pool && i < pool->size; i++) {
        uint8_t *body = pool->things + (uint32_t)i * PERSON_SIZE;
        n += !(pool->flags[i] & 0x80) && is_scripted(body) && (from_home(body) || in_any_place_room(position_of(body)));
    }
    return n;
}

int free_places(void) {
    const Pool *pool = people();
    int free = 0;
    for (int i = 0; pool && i < pool->size; i++) free += (pool->flags[i] & 0x80) != 0;
    return free > FREE_PEOPLE ? free - FREE_PEOPLE : 0;
}

int create_person(int model, int type, const Point *at) {
    if (!command(HAS_MODEL_LOADED, "i", model)) {
        command(REQUEST_MODEL, "i", model);
        return 0;
    }
    command(CREATE_CHAR, "iifff", type, model, (double)at->x, (double)at->y, (double)(at->z - DOWN));
    int handle = created_handle(people(), DELETE_CHAR);
    command(RELEASE_MODEL, "i", model);
    return body_of(handle) ? handle : 0;
}

uint8_t *body_of(int handle) { return thing_of(people(), PERSON_SIZE, handle); }

int health_of(int handle) {
    command(GET_CHAR_HEALTH, "i", handle);
    return results[0];
}

int runs_away(int handle, int health, int shooting) {
    if (health_of(handle) >= health && !(shooting && distance(player_position(), position_of(body_of(handle))) < NOISE_RADIUS)) return 0;
    command(FREEZE_CHAR_POSITION, "ii", handle, 0);
    command(CLEAR_CHAR_TASKS, "i", handle);
    command(TASK_SMART_FLEE_CHAR, "ipfi", handle, 60.0, 30000);
    let_go(handle);
    return 1;
}

void let_go(int handle) {
    command(FREEZE_CHAR_POSITION, "ii", handle, 0);
    command(RELEASE_CHAR, "i", handle);
}

static int is_always_there(const char *file) { return !_stricmp(file, "PED"); }

/* The animation files in use, and how many places and homes use each one. For the game we are one script, so it would throw a file out as
 * soon as one of them releases it. */
#define MOST_FILES_IN_USE 64
static struct { char name[16]; int users; } g_files[MOST_FILES_IN_USE];

/* Its entry, or a free one, or NULL when the list is full. */
static int *users_of(const char *file) {
    int free = -1;
    for (int i = 0; i < MOST_FILES_IN_USE; i++) {
        if (g_files[i].users && !_stricmp(g_files[i].name, file)) return &g_files[i].users;
        if (!g_files[i].users && free < 0) free = i;
    }
    if (free < 0) return NULL;
    strncpy(g_files[free].name, file, sizeof g_files[free].name - 1);
    return &g_files[free].users;
}

void request_animations(const char *file) {
    if (is_always_there(file)) return;
    int *users = users_of(file);
    if (!users || !(*users)++) command(REQUEST_ANIMATION, "s", file);
}

void release_animations(const char *file) {
    if (is_always_there(file)) return;
    int *users = users_of(file);
    if (users && *users && !--*users) command(REMOVE_ANIMATION, "s", file);
}

void keep_animations(void) {
    static int next;
    next = (next + 1) % MOST_FILES_IN_USE;
    if (g_files[next].users && !has_animations(g_files[next].name)) command(REQUEST_ANIMATION, "s", g_files[next].name);
}

int has_animations(const char *file) { return is_always_there(file) || command(HAS_ANIMATION_LOADED, "s", file); }
