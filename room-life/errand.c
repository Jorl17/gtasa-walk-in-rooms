#include "errand.h"
#include "person.h"
#include "room.h"
#include "settings.h"
#include <math.h>
#include <stdlib.h>

#define NEAREST 1.2f       /* metres that somebody walks at least */
#define FARTHEST 5.0f
#define BEFORE_THING 0.55f /* metres from the middle of a person to the thing that he handles */
#define STEP 0.4f          /* metres between two tests of the floor */
#define HALF_WIDTH 0.35f   /* of a person who walks */
#define LINES 4            /* on each side of the middle, 9 cm apart, so that the leg of a table does not fit between them */
#define NEXT_TO 0.8f       /* metres from the way to somebody else */
#define CJ_NEAR 35.0f      /* metres. Farther away nobody sees the difference. */
#define ARRIVED 0.25f
#define STUCK_MS 3000
#define TURN_MS 900
#define MOST_STOPS 4
#define TRIES 6            /* directions that we test for the next stop, one in each update */

/* Heights from the middle of a person. */
#define KNEE -0.65f
#define SEAT -0.48f
#define TABLE -0.29f
#define HIP -0.15f
#define HEAD 0.65f

static const char KNEEL[] = "Copbrowse_loop", LOOK[] = "Coplook_loop", STAND[] = "IDLE_stance";
static int g_on = 1;

void read_errands(const char *path) { g_on = read_number("General", "Errands", 1, path); }

static Point ahead_of(const Point *from, float x, float y, float metres, float up) { return (Point){from->x + x * metres, from->y + y * metres, from->z + up}; }

/* Whether nothing is in the way for a body, or for its part at this height. */
static int is_free(const Point *from, float x, float y, float metres, float height) {
    for (int side = -LINES; side <= LINES; side++) {
        Point a = {from->x - y * HALF_WIDTH * (float)side / LINES, from->y + x * HALF_WIDTH * (float)side / LINES, from->z + height}, b = {a.x + x * metres, a.y + y * metres, a.z};
        if (!clear_way(&a, &b)) return 0;
    }
    return 1;
}

/* Whether he can walk there. The top of a table is thin, so we test its height as well. */
static int can_walk(const Point *from, float x, float y, float metres) {
    return is_free(from, x, y, metres, HIP) && is_free(from, x, y, metres, TABLE) && is_free(from, x, y, metres, SEAT) && is_free(from, x, y, metres, KNEE);
}

/* The same floor all the way, without a step, a stair or a hole. */
static int is_level(const Point *from, float x, float y, float metres) {
    for (float d = 0; d < metres + STEP; d += STEP) {
        Point top = ahead_of(from, x, y, fminf(d, metres), HIP), above = top, below = top;
        above.z = from->z - 0.85f;
        below.z = from->z - 1.2f;
        if (!clear_way(&top, &above) || clear_way(&top, &below)) return 0;
    }
    return 1;
}

static int somebody_near(const Point *from, float x, float y, float metres, const uint8_t *me) {
    const Pool *pool = people();
    for (int i = 0; pool && i < pool->size; i++) {
        uint8_t *body = pool->things + (uint32_t)i * PERSON_SIZE;
        if (pool->flags[i] & 0x80 || body == me) continue;
        const Point *at = position_of(body);
        float dx = at->x - from->x, dy = at->y - from->y, along = fminf(fmaxf(dx * x + dy * y, 0), metres);
        if (fabsf(at->z - from->z) < 1.5f && hypotf(dx - x * along, dy - y * along) < NEXT_TO) return 1;
    }
    return 0;
}

static void go(Errand *e, int handle, const Point *to, int stage) {
    command(CLEAR_CHAR_TASKS, "i", handle);
    command(TASK_GO_STRAIGHT_TO_COORD, "ifffii", handle, (double)to->x, (double)to->y, (double)to->z, WALK, NEVER_WARP);
    e->stage = stage;
    e->best = 1e9f;
    e->since = game_time();
}

/* Whether he can walk straight from here to there. */
static int is_way(const Point *from, const Point *to, const uint8_t *me) {
    float x = to->x - from->x, y = to->y - from->y, metres = hypotf(x, y);
    if (metres < 0.1f) return 1;
    x /= metres;
    y /= metres;
    return can_walk(from, x, y, metres) && is_free(from, x, y, metres, HEAD) && is_level(from, x, y, metres) && !somebody_near(from, x, y, metres, me);
}

int way_is_free(const Point *from, const Point *to) {
    float x = to->x - from->x, y = to->y - from->y, metres = hypotf(x, y);
    if (metres < 0.1f) return 1;
    x /= metres;
    y /= metres;
    return is_level(from, x, y, metres) && can_walk(from, x, y, metres) && is_free(from, x, y, metres, HEAD);
}

/* Outdoors the pavement slopes, so we only ask for a floor under each step that is no step up or down higher than a kerb. */
int street_is_free(const Point *from, const Point *to) {
    float x = to->x - from->x, y = to->y - from->y, metres = hypotf(x, y);
    if (metres < 0.1f) return 1;
    x /= metres;
    y /= metres;
    for (float d = 0; d < metres + STEP; d += STEP) {
        float part = fminf(d, metres) / metres;
        Point top = {from->x + x * fminf(d, metres), from->y + y * fminf(d, metres), from->z + (to->z - from->z) * part + HIP}, high = top, low = top;
        high.z -= 0.55f + HIP;
        low.z -= 1.45f + HIP;
        if (!clear_way(&top, &high) || clear_way(&top, &low)) return 0;
    }
    return is_free(from, x, y, metres, HIP) && is_free(from, x, y, metres, HEAD);
}

int somebody_on_way(const Point *from, const Point *to, const uint8_t *me) {
    float x = to->x - from->x, y = to->y - from->y, metres = hypotf(x, y);
    if (metres < 0.1f) return 0;
    return somebody_near(from, x / metres, y / metres, metres, me);
}

/* Whether a standing body fits here: nothing within a hand around it or through it from the knees to the head, and a floor under it. */
int body_fits(const Point *at) {
    Point head = {at->x, at->y, at->z + HEAD}, knee = {at->x, at->y, at->z + KNEE};
    if (!clear_way(&head, &knee)) return 0;
    for (int i = 0; i < 4; i++) {
        float x = i == 0 ? 1.f : i == 1 ? -1.f : 0, y = i == 2 ? 1.f : i == 3 ? -1.f : 0;
        for (int h = 0; h < 3; h++) {
            const float heights[] = {KNEE, HIP, HEAD};
            Point a = {at->x, at->y, at->z + heights[h]}, b = {at->x + x * 0.3f, at->y + y * 0.3f, a.z};
            if (!clear_way(&a, &b)) return 0;
        }
    }
    Point top = {at->x, at->y, at->z + HIP}, above = {at->x, at->y, at->z - 0.85f}, below = {at->x, at->y, at->z - 1.2f};
    return clear_way(&top, &above) && !clear_way(&top, &below);
}

/* Whether somebody may look for a direction now. Only one person does it in a frame, because it costs up to some 400 tests of a line of sight. */
static int may_look(void) {
    static uint32_t last;
    if (game_time() == last) return 0;
    last = game_time();
    return 1;
}

/* Find something to do in one direction from here, and choose what. */
static int find_goal(Errand *e, const Point *from, const uint8_t *me) {
    const Point home = *from;
    float angle = (float)(rand() % 360) * 0.0174532925f, x = -sinf(angle), y = cosf(angle), way = FARTHEST;
    /* Find how far he can walk, and stop before the thing that ends the way. */
    while (way >= NEAREST && !can_walk(&home, x, y, way + BEFORE_THING)) way -= STEP;
    if (way < NEAREST) return 0;
    int at_thing = way < FARTHEST;
    if (!at_thing) way = NEAREST + (FARTHEST - NEAREST) * (float)(rand() % 100) / 100;
    Point goal = ahead_of(&home, x, y, way, 0);
    if (!in_any_place_room(&goal) || somebody_near(&home, x, y, way, me) || !is_free(&home, x, y, way, HEAD) || !is_level(&home, x, y, way)) return 0;
    /* A thing that he can look over is a table or a stack. In the open he picks something up from the floor or only stands for a moment. */
    int low = at_thing && is_free(&goal, x, y, BEFORE_THING + STEP + 0.2f, HEAD);
    static const struct { const char *file, *motion; } at_low[] = {{ERRAND_ANIMATIONS, "liftup105"}, {ERRAND_ANIMATIONS, "putdwn105"}, {ERRAND_ANIMATIONS, "liftup05"}, {KNEELING_ANIMATIONS, KNEEL}},
        in_the_open[] = {{ERRAND_ANIMATIONS, "liftup"}, {ERRAND_ANIMATIONS, "putdwn"}, {KNEELING_ANIMATIONS, KNEEL}, {"PED", STAND}},
        at_wall[] = {{KNEELING_ANIMATIONS, LOOK}, {KNEELING_ANIMATIONS, KNEEL}, {"PED", STAND}, {KNEELING_ANIMATIONS, LOOK}};
    int k = rand() % 4;
    e->file = low ? at_low[k].file : at_thing ? at_wall[k].file : in_the_open[k].file;
    e->motion = low ? at_low[k].motion : at_thing ? at_wall[k].motion : in_the_open[k].motion;
    e->goal = goal;
    return 1;
}

int start_errand(Errand *e, int handle, float heading) {
    uint8_t *me = body_of(handle);
    if (!g_on || !me || !has_animations(ERRAND_ANIMATIONS) || !has_animations(KNEELING_ANIMATIONS)) return 0;
    const Point home = *position_of(me);
    if (!in_any_place_room(&home) || distance(&home, player_position()) > CJ_NEAR || !may_look() || !find_goal(e, &home, me)) return 0;
    e->home = home;
    e->heading = heading;
    e->stops = rand() % MOST_STOPS;
    e->tries = 0;
    command(FREEZE_CHAR_POSITION, "ii", handle, 0);
    go(e, handle, &e->goal, GOING);
    return 1;
}

/* Go on to another point, when there is one from which he can walk home. Returns 1 also while he still looks for one. */
static int next_stop(Errand *e, int handle) {
    const uint8_t *me = body_of(handle);
    const Point here = *position_of(body_of(handle));
    if (e->stops <= 0) return 0;
    if (!may_look()) return 1;
    int found = find_goal(e, &here, me) && is_way(&e->goal, &e->home, me);
    if (found || ++e->tries == TRIES) {
        e->stops--;
        e->tries = 0;
    }
    if (found) go(e, handle, &e->goal, GOING);
    return found || e->stops > 0;
}

static int repeats(const char *motion) { return motion == KNEEL || motion == LOOK || motion == STAND; }

/* Returns 1 when he is there, and -1 when he cannot get there. */
static int walk_on(Errand *e, int handle, const Point *to) {
    const Point *here = position_of(body_of(handle));
    float left = hypotf(to->x - here->x, to->y - here->y);
    if (left < ARRIVED) return 1;
    if (left < e->best - 0.1f) {
        e->best = left;
        e->since = game_time();
    } else if (game_time() - e->since > STUCK_MS) return -1;
    return 0;
}

int update_errand(Errand *e, int handle) {
    int there;
    switch (e->stage) {
    case NO_ERRAND: return 0;
    case GOING:
        there = walk_on(e, handle, &e->goal);
        if (there > 0) {
            command(TASK_PLAY_ANIM, "issfiiiii", handle, e->motion, e->file, 4.0, repeats(e->motion), 0, 0, 0, -1);
            e->stage = WORKING;
            e->until = game_time() + (repeats(e->motion) ? 5000 : 2000) + (uint32_t)(rand() % 5000);
        } else if (there < 0) go(e, handle, &e->home, COMING_BACK);
        break;
    case WORKING:
        if (game_time() >= e->until && !next_stop(e, handle)) go(e, handle, &e->home, COMING_BACK);
        break;
    case COMING_BACK:
        there = walk_on(e, handle, &e->home);
        if (!there) break;
        if (there < 0 && distance(position_of(body_of(handle)), &e->home) > 0.6f) { /* somebody is in his way: he tries again */
            go(e, handle, &e->home, COMING_BACK);
            break;
        }
        command(TASK_ACHIEVE_HEADING, "if", handle, (double)e->heading);
        e->stage = TURNING_BACK;
        e->since = game_time();
        break;
    case TURNING_BACK:
        if (game_time() - e->since >= TURN_MS) e->stage = NO_ERRAND;
        break;
    }
    return e->stage != NO_ERRAND;
}
