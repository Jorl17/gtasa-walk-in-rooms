/* Tests of the people of the places.
 *     test_crowd.exe --units [--without]
 *         Visits, actions, choices, owners and passers-by in a small shop that the test builds. --without switches visits and passers-by
 *         off, and then the tests of those must fail.
 *     test_crowd.exe <settings file> --all
 *         Three minutes in every place of the settings, with only a flat floor in the world: nothing may crash, people come in from the street
 *         where there is one, and everybody on a seat is exactly there.
 *     test_crowd.exe <settings file> <folder with the town> <way> [more ways]
 *         Walks CJ through a town and counts the people of our places.
 *     test_crowd.exe <settings file> <folder with the town> --day <folder for the lists> <place> [more places]
 *         A day of 24 hours of the game in each place, with CJ inside. Writes day_<place>.txt: what each person does, minute by minute.
 * The town: town.bin has the triangles that stop a look for the game. osa_new.txt and osa_old.txt have what Open San Andreas and the scripts create, now
 * and before crowd.c. shops.txt has the shops with customers.
 * way: a text file with a line "x y z seconds speed" for each point: CJ goes there with this speed in metres per
 * second, stands and looks around for some seconds.
 * ROOM_LOG=1 in the environment lists everybody who appears. */
#include "crowd.c"
#include "visitor.c"
#include "visit.c"
#include "things.c"
#include "choice.c"
#include "owner.c"
#include "passer.c"
#include "errand.c"
#include "person.c"
#include "room.c"
#include "settings.c"

#define SLOTS 140
#define STEP_MS 50
#define LOADING_MS 300
#define NEAREST_IN_VIEW 50.0f
#define TOO_CLOSE 25.0f /* metres, for the test. Farther away it can happen: through the windows of another shop between, or when the camera
                         * turns to a place while its script still makes its people. */

static uint8_t g_bodies[SLOTS][PERSON_SIZE], g_flags[SLOTS], g_player[PERSON_SIZE];
static float g_health[SLOTS];
static Pool g_people = {(uint8_t *)g_bodies, g_flags, SLOTS};
static uint32_t g_now = 1000, g_start;
static Point g_camera, g_look;
static int g_rays, g_failed, g_may_run[8], g_log;
static char g_scripts[8][8];
static FILE *g_day; /* the list of a day, or NULL */
static const Place *g_day_place;
int32_t results[MOST_RESULTS];

typedef struct { float a[3], e1[3], e2[3], middle[3], radius; } Triangle;
typedef struct { Triangle *list; int count; } Town;
static Town g_town, g_whole;

static int g_left;
static void check(int ok, const char *what) {
    printf("%s  %s\n", ok ? "ok    " : "FAILED", what);
    g_failed += !ok;
}

static void add_triangle(Town *town, const float *t) {
    Triangle *r = &town->list[town->count++];
    memset(r, 0, sizeof *r);
    for (int i = 0; i < 3; i++) {
        r->a[i] = t[i]; r->e1[i] = t[3 + i] - t[i]; r->e2[i] = t[6 + i] - t[i];
        r->middle[i] = (t[i] + t[3 + i] + t[6 + i]) / 3;
    }
    for (int k = 0; k < 3; k++) r->radius = fmaxf(r->radius, sqrtf(powf(t[3 * k] - r->middle[0], 2) + powf(t[3 * k + 1] - r->middle[1], 2) + powf(t[3 * k + 2] - r->middle[2], 2)));
}

static Town load(const char *folder, const char *name) {
    char path[MAX_PATH];
    float t[9];
    Town town = {0};
    snprintf(path, sizeof path, "%s/%s", folder, name);
    FILE *f = fopen(path, "rb");
    if (!f) { printf("no %s\n", path); exit(2); }
    fseek(f, 0, SEEK_END);
    town.list = calloc((size_t)ftell(f) / sizeof t + 1, sizeof(Triangle));
    rewind(f);
    while (fread(t, sizeof t, 1, f)) add_triangle(&town, t);
    fclose(f);
    return town;
}

/* Only the triangles near a point, so that a day in one place does not test the whole town. */
static Town near_part(const Town *all, float x, float y, float radius) {
    Town part = {calloc((size_t)all->count + 1, sizeof(Triangle)), 0};
    for (int i = 0; i < all->count; i++)
        if (hypotf(all->list[i].middle[0] - x, all->list[i].middle[1] - y) < radius + all->list[i].radius) part.list[part.count++] = all->list[i];
    return part;
}

/* A point in a door or window of a place, with the frame and everything else there. */
static int in_opening(const Point *p) {
    for (int i = 0; i < g_place_count; i++) {
        const PlaceRoom *r = &g_places[i].room;
        if (!in_place_room(r, p, 2)) continue;
        for (int k = 0; k < r->opening_count; k++) {
            float x = p->x - r->openings[k].x, y = p->y - r->openings[k].y, out = x * r->openings[k].out_x + y * r->openings[k].out_y;
            if (out < 0.6f && out > -r->openings[k].depth - 0.6f && fabsf(x * r->openings[k].out_y - y * r->openings[k].out_x) < r->openings[k].half_width) return 1;
        }
    }
    return 0;
}

/* open: doors and windows stop no look, as for the eyes of the player. */
static int is_clear(const Point *from, const Point *to, int open) {
    const Town *town = &g_town;
    float d[3] = {to->x - from->x, to->y - from->y, to->z - from->z}, o[3] = {from->x, from->y, from->z}, squared = d[0] * d[0] + d[1] * d[1] + d[2] * d[2] + 1e-9f;
    for (int i = 0; i < town->count; i++) {
        const Triangle *t = &town->list[i];
        float s[3], h[3], q[3], m[3], along = 0, off = 0;
        for (int k = 0; k < 3; k++) { m[k] = t->middle[k] - o[k]; along += m[k] * d[k]; }
        along = fminf(fmaxf(along / squared, 0), 1);
        for (int k = 0; k < 3; k++) off += (m[k] - along * d[k]) * (m[k] - along * d[k]);
        if (off > t->radius * t->radius) continue;
        h[0] = d[1] * t->e2[2] - d[2] * t->e2[1]; h[1] = d[2] * t->e2[0] - d[0] * t->e2[2]; h[2] = d[0] * t->e2[1] - d[1] * t->e2[0];
        float det = t->e1[0] * h[0] + t->e1[1] * h[1] + t->e1[2] * h[2];
        if (fabsf(det) < 1e-9f) continue;
        for (int k = 0; k < 3; k++) s[k] = o[k] - t->a[k];
        float u = (s[0] * h[0] + s[1] * h[1] + s[2] * h[2]) / det;
        q[0] = s[1] * t->e1[2] - s[2] * t->e1[1]; q[1] = s[2] * t->e1[0] - s[0] * t->e1[2]; q[2] = s[0] * t->e1[1] - s[1] * t->e1[0];
        float v = (d[0] * q[0] + d[1] * q[1] + d[2] * q[2]) / det, at = (t->e2[0] * q[0] + t->e2[1] * q[1] + t->e2[2] * q[2]) / det;
        if (u < 0 || v < 0 || u + v > 1 || at <= 0 || at >= 1) continue;
        if (!open || !in_opening(&(Point){o[0] + d[0] * at, o[1] + d[1] * at, o[2] + d[2] * at})) return 0;
    }
    return 1;
}

uint32_t game_time(void) { return g_now; }
int in_cutscene(void) { return 0; }
static int g_minute = 780;
int game_minute(void) { return g_minute; }
int day_of_week(void) { return 3; }
static int g_mission, g_brought;
int on_mission(void) { return g_mission; }
int life_expects(void) { return 0; }
int is_from_home(const uint8_t *body) { (void)body; return 0; }
const Point *player_position(void) { return position_of(g_player); }
const Point *camera_position(void) { return &g_camera; }
Pool *people(void) { return &g_people; }
Point *position_of(uint8_t *thing) { return (Point *)(void *)(thing + 4); }
void put_exactly(uint8_t *thing, const Point *at) { *position_of(thing) = *at; }
void light_person(uint8_t *body) { (void)body; }
float distance(const Point *a, const Point *b) { return sqrtf((a->x - b->x) * (a->x - b->x) + (a->y - b->y) * (a->y - b->y) + (a->z - b->z) * (a->z - b->z)); }
/* The time of our code without the tests of a line of sight, which are slow here and are the game's own there. */
static double g_ray_ms, g_own_ms;
static int g_own_steps, g_most_rays;
static double now_ms(void) {
    LARGE_INTEGER frequency, now;
    QueryPerformanceFrequency(&frequency);
    QueryPerformanceCounter(&now);
    return (double)now.QuadPart * 1000 / (double)frequency.QuadPart;
}
int clear_way(const Point *from, const Point *to) {
    double start = now_ms();
    int clear = is_clear(from, to, 0);
    g_ray_ms += now_ms() - start;
    g_rays++;
    return clear;
}
int clear_view(const Point *from, const Point *to) { return clear_way(from, to); }
static int g_busy_task[SLOTS], g_mission_people;
int has_own_task(const uint8_t *body) { return g_busy_task[(body - g_bodies[0]) / PERSON_SIZE]; }
void make_script_char(uint8_t *body) {
    if (body[MADE_BY_AT] != BY_THE_GAME) return;
    body[MADE_BY_AT] = BY_A_SCRIPT;
    g_mission_people++;
}
void set_script_variable(const char *script, int variable, int value) {
    (void)variable;
    for (int i = 0; i < 8; i++)
        if (!g_scripts[i][0] || !strcmp(g_scripts[i], script)) { strcpy(g_scripts[i], script); g_may_run[i] = value; return; }
}
uint8_t *thing_of(Pool *pool, uint32_t size, int handle) {
    return handle > 0 && pool->flags[handle >> 8] == (uint8_t)handle ? pool->things + (uint32_t)(handle >> 8) * size : NULL;
}
void log_line(const char *format, ...) {
    va_list args;
    if (g_day) {
        char line[300];
        va_start(args, format);
        vsnprintf(line, sizeof line, format, args);
        va_end(args);
        int other = 0; /* a line about another place */
        for (int i = 0; i < g_place_count; i++) {
            size_t n = strlen(g_places[i].name);
            other |= &g_places[i] != g_day_place && !strncmp(line, g_places[i].name, n) && line[n] == ':';
        }
        if (!other) fprintf(g_day, "        %02d:%02d  %s\n", g_minute / 60, g_minute % 60, line);
    }
    if (!g_log) return;
    va_start(args, format);
    printf("%6.1f s  ", g_now / 1000.0);
    vprintf(format, args);
    printf("\n");
    va_end(args);
}

static int on_screen(const Point *p) {
    float x = p->x - g_camera.x, y = p->y - g_camera.y, z = p->z - g_camera.z;
    float ahead = x * g_look.x + y * g_look.y, side = fabsf(x * g_look.y - y * g_look.x);
    return ahead > -1.5f && side < ahead * 0.95f + 2.1f && fabsf(z) < ahead * 0.55f + 1.8f;
}

/* What the player really sees, with open doors and clear windows, of a person who stands on the floor under this point. */
static int truly_seen(const Point *at) {
    if (!on_screen(at)) return 0;
    for (float up = -0.6f; up < 0.8f; up += 0.45f)
        if (is_clear(&g_camera, &(Point){at->x, at->y, at->z + up}, 1)) return 1;
    return 0;
}

static int g_customers_in_view, g_short_lives; /* people whom we delete soon after we created them */
static uint32_t g_born[SLOTS];
static int g_frozen[SLOTS], g_no_floor[SLOTS];
#define SHORT_LIFE_MS 10000
static int g_changes, g_in_view, g_far_in_view, g_created;
static float g_nearest = 1e9f;
static void changed(const Point *at, const char *what) {
    g_changes++;
    if (g_now < g_start + ARRIVAL_MS || !truly_seen(at)) return; /* the screen is dark at the start */
    float away = distance(&g_camera, at);
    if (away > NEAREST_IN_VIEW) { g_far_in_view++; return; }
    if (!strcmp(what, "is created as a customer")) g_customers_in_view++;
    g_in_view++;
    g_nearest = fminf(g_nearest, away);
    log_line("SEEN: somebody %s at %.1f %.1f, %.1f m away", what, at->x, at->y, away);
}

static int make(const Point *at) {
    for (int i = 0; i < SLOTS; i++)
        if (g_flags[i] & 0x80) {
            g_flags[i] = (uint8_t)((g_flags[i] + 1) & 0x7F);
            memset(g_bodies[i], 0, PERSON_SIZE);
            *position_of(g_bodies[i]) = *at;
            g_bodies[i][MADE_BY_AT] = BY_A_SCRIPT;
            *(int *)(void *)(g_bodies[i] + KIND_AT) = 4;
            *(float *)(void *)(g_bodies[i] + HEALTH_AT) = 100;
            g_health[i] = 100;
            g_frozen[i] = 0;
            g_born[i] = g_now;
            *(int16_t *)(void *)(g_bodies[i] + MODEL_AT) = (int16_t)(1000 + i);
            g_busy_task[i] = 0;
            return i << 8 | g_flags[i];
        }
    return 0;
}
static void unmake(int handle) { g_flags[handle >> 8] |= 0x80; }

/* What the commands did to each person, for the tests. */
static Point g_goals[SLOTS];
static int g_walks[SLOTS], g_errands, g_through, g_too_low, g_released, g_deleted, g_turns[SLOTS];
static float g_turned_to[SLOTS];
/* The models and animation files that the add-on asked for and has not given back. A model takes LOADING_MS while g_slow_models is on. */
#define MOST_MODELS 300
static int g_slow_models, g_models_kept, g_files_released, g_files_requested, g_files_lost;
static uint32_t g_model_asked[MOST_MODELS];
static char g_anim[SLOTS][24];
int command(enum Command number, const char *types, ...) {
    int n[3] = {0}, k = 0, m = 0;
    float f[4] = {0};
    const char *s = NULL;
    va_list args;
    va_start(args, types);
    for (const char *t = types; *t; t++) {
        if (*t == 'i') { int v = va_arg(args, int); if (k < 3) n[k++] = v; }
        else if (*t == 'f') { double v = va_arg(args, double); if (m < 4) f[m++] = (float)v; }
        else if (*t == 's') { const char *text = va_arg(args, const char *); if (!s) s = text; }
    }
    va_end(args);
    int slot = n[0] >> 8;
    switch (number) {
    case HAS_MODEL_LOADED: return !g_slow_models || (g_model_asked[n[0]] && g_now - g_model_asked[n[0]] >= LOADING_MS);
    case REQUEST_MODEL: if (!g_model_asked[n[0]]) { g_model_asked[n[0]] = g_now; g_models_kept++; } return 1;
    case RELEASE_MODEL: if (g_model_asked[n[0]]) { g_model_asked[n[0]] = 0; g_models_kept--; } return 1;
    case REQUEST_ANIMATION: g_files_requested++; return 1;
    case REMOVE_ANIMATION: g_files_released++; return 1;
    case HAS_ANIMATION_LOADED: return !g_files_lost;
    case IS_POINT_ON_SCREEN: return on_screen(&(Point){f[0], f[1], f[2]});
    case CREATE_CHAR: {
        Point at = {f[0], f[1], f[2] + 1.2f}; /* the game puts him on the floor */
        for (int i = 0; i < 50 && is_clear(&at, &(Point){at.x, at.y, at.z - 1}, 0); i++) at.z -= 0.05f;
        results[0] = make(&at);
        g_created++;
        changed(&at, "appears");
        return 1;
    }
    case CREATE_RANDOM_CHAR: { Point at = {f[0], f[1], f[2]}; results[0] = make(&at); g_brought++; changed(&at, "is brought as a passer-by"); return 1; }
    case DELETE_CHAR: changed(position_of(body_of(n[0])), "disappears"); unmake(n[0]); g_deleted++; g_short_lives += g_now - g_born[slot] < SHORT_LIFE_MS; return 1;
    case TASK_WANDER_STANDARD: g_left += n[0] != 0 && body_of(n[0])[MADE_BY_AT] == BY_A_SCRIPT; return 1;
    case RELEASE_CHAR: body_of(n[0])[MADE_BY_AT] = BY_THE_GAME; g_released++; g_walks[slot] = 0; return 1;
    case GET_CHAR_HEALTH: results[0] = (int)g_health[slot]; return 1;
    case IS_CHAR_DEAD: return g_health[slot] <= 0;
    case IS_PLAYER_TARGETTING_CHAR: case IS_CHAR_SHOOTING: return 0;
    case TASK_GO_STRAIGHT_TO_COORD:
        g_goals[slot] = (Point){f[0], f[1], f[2]};
        g_walks[slot] = 1;
        g_errands++;
        if (g_frozen[slot]) { printf("FAILED  a person walks while he is held\n"); g_failed++; }
        return 1;
    case CLEAR_CHAR_TASKS: g_walks[slot] = 0; return 1;
    case FREEZE_CHAR_POSITION: g_frozen[slot] = n[1]; if (n[1]) g_walks[slot] = 0; return 1;
    case TASK_ACHIEVE_HEADING: g_turned_to[slot] = f[0]; g_turns[slot]++; return 1;
    case TASK_PLAY_ANIM: case TASK_PLAY_ANIM_ALWAYS: snprintf(g_anim[slot], sizeof g_anim[slot], "%s", s ? s : ""); g_walks[slot] = 0; return 1;
    default: return 1;
    }
}

/* ---- Open San Andreas and the scripts */
typedef struct { float x, y, radius, last; int count, on, handles[16]; Point at[16]; uint32_t next; int script, ready; } Circle;
typedef struct { Circle list[64]; int count; } Circles;
static Circles g_sellers, g_old, g_own_scripts;

static Circles circles(const char *folder, const char *name) {
    char path[MAX_PATH];
    Circles all = {0};
    snprintf(path, sizeof path, "%s/%s", folder, name);
    FILE *f = fopen(path, "r");
    if (!f) { printf("no %s\n", path); exit(2); }
    for (Circle *c = all.list; fscanf(f, "%f %f %f %f %d", &c->x, &c->y, &c->radius, &c->last, &c->count) == 5; c = &all.list[++all.count])
        for (int i = 0; i < c->count; i++) fscanf(f, "%f %f %f", &c->at[i].x, &c->at[i].y, &c->at[i].z);
    fclose(f);
    return all;
}

/* The people of a circle, all at once and without a look at the camera. */
static void update_circle(Circle *c, const Point *cj) {
    float away = hypotf(cj->x - c->x, cj->y - c->y);
    int on = away < (c->on && c->last > 0 ? c->last : c->radius);
    if (!on || c->on) c->next = g_now + LOADING_MS;
    if (on && g_now < c->next) return; /* the game loads the model */
    for (int i = 0; i < c->count && on != c->on; i++) {
        if (on) { c->handles[i] = make(&c->at[i]); }
        else unmake(c->handles[i]);
        changed(&c->at[i], on ? "appears" : "disappears");
    }
    c->on = on;
}

/* [Shop.] of Open San Andreas. It takes a passer-by whom it sees from the door and gives him a task. When there is none and CJ is close, it
 * creates somebody at an exit without a look at the camera. A shop without exits never does that. */
typedef struct { float x, y, radius, wait[2], pick; int most, exit_count, handles[4]; Point door, exits[4]; uint32_t next, until[4]; } Shop;
static Shop g_shops[32];
static int g_shop_count, g_visits;

static void read_shops(const char *folder) {
    char path[MAX_PATH];
    snprintf(path, sizeof path, "%s/shops.txt", folder);
    FILE *f = fopen(path, "r");
    if (!f) { printf("no %s\n", path); exit(2); }
    for (Shop *s = g_shops; fscanf(f, "%f %f %f %d %f %f %f %f %f %f %d", &s->x, &s->y, &s->radius, &s->most, &s->wait[0], &s->wait[1], &s->door.x, &s->door.y, &s->door.z, &s->pick, &s->exit_count) == 11; s = &g_shops[++g_shop_count])
        for (int i = 0; i < s->exit_count; i++) fscanf(f, "%f %f %f", &s->exits[i].x, &s->exits[i].y, &s->exits[i].z);
    fclose(f);
}

static void leave_shop(Shop *s, int i) {
    if (s->handles[i] && body_of(s->handles[i])) g_busy_task[s->handles[i] >> 8] = 0;
    s->handles[i] = 0;
}

static void update_shop(Shop *s, const Point *cj) {
    int here = 0;
    for (int i = 0; i < s->most; i++) {
        if (s->handles[i] && (!body_of(s->handles[i]) || g_now > s->until[i] || hypotf(cj->x - s->x, cj->y - s->y) > s->radius)) leave_shop(s, i);
        if (s->handles[i]) *position_of(body_of(s->handles[i])) = (Point){s->x, s->y, s->door.z};
        here += s->handles[i] != 0;
    }
    if (hypotf(cj->x - s->x, cj->y - s->y) > s->radius) { s->next = 0; return; }
    if (!s->next) s->next = g_now + 3000;
    if (g_now < s->next || here == s->most) return;
    s->next = g_now + (uint32_t)((s->wait[0] + (s->wait[1] - s->wait[0]) * (float)(rand() % 100) / 100) * 1000);
    int handle = 0;
    for (int i = 0; i < SLOTS && !handle; i++) {
        const Point *p = position_of(g_bodies[i]);
        if (!(g_flags[i] & 0x80) && g_bodies[i][MADE_BY_AT] == BY_THE_GAME && !g_busy_task[i] && hypotf(p->x - s->door.x, p->y - s->door.y) < s->pick && is_clear(p, &s->door, 0)) handle = i << 8 | g_flags[i];
    }
    if (!handle && s->exit_count && fabsf(cj->x - s->x) < NEAR_SHOP && fabsf(cj->y - s->y) < NEAR_SHOP) {
        const Point *at = &s->exits[rand() % s->exit_count];
        handle = make(at);
        g_bodies[handle >> 8][MADE_BY_AT] = BY_THE_GAME;
        changed(at, "is created as a customer");
    }
    for (int i = 0; handle && i < s->most; i++)
        if (!s->handles[i]) { s->handles[i] = handle; s->until[i] = g_now + 40000; g_visits++; g_busy_task[handle >> 8] = 1; break; }
}

/* The game walks people in the street about, and removes them when the player does not see them. */
static void update_street(void) {
    for (int i = 0; i < SLOTS; i++) {
        if (g_flags[i] & 0x80 || g_bodies[i][MADE_BY_AT] != BY_THE_GAME || g_busy_task[i]) continue;
        Point *p = position_of(g_bodies[i]);
        p->x += cosf((float)i) * 0.065f;
        p->y += sinf((float)i) * 0.065f;
        if (distance(p, &g_camera) > 35 && !on_screen(p)) g_flags[i] |= 0x80;
    }
}

/* The floor under somebody who walks: the game keeps his feet on it. */
static void keep_on_floor(Point *p) {
    for (float up = 0.5f; up > -0.6f; up -= 0.05f)
        if (!is_clear(&(Point){p->x, p->y, p->z + up - 0.95f}, &(Point){p->x, p->y, p->z + up - 1.05f}, 0)) { p->z += up; return; }
}

/* People of ours who walk. */
static void update_walkers(void) {
    for (int i = 0; i < SLOTS; i++) {
        if (g_flags[i] & 0x80 || !g_walks[i]) { g_walks[i] = 0; continue; }
        Point *p = position_of(g_bodies[i]), old = *p;
        float x = g_goals[i].x - p->x, y = g_goals[i].y - p->y, d = hypotf(x, y);
        if (d < 0.1f) { g_walks[i] = 0; continue; }
        p->x += x / d * 0.065f;
        p->y += y / d * 0.065f;
        if (g_day && hypotf(p->x - g_day_place->room.middle.x, p->y - g_day_place->room.middle.y) > 30) continue; /* the town ends there */
        const Point front = {p->x + x / d * 0.15f, p->y + y / d * 0.15f, p->z - 0.4f}, back = {old.x, old.y, old.z - 0.4f};
        if (!is_clear(&back, &front, 1)) { /* people push doors open */ g_through++; log_line("THROUGH: at %.2f %.2f %.2f", p->x, p->y, p->z); }
        if (is_clear(&(Point){p->x, p->y, p->z - 0.6f}, &(Point){p->x, p->y, p->z - 1.6f}, 0)) {
            /* Between a doorstep and the floor there can be a slit, so one step alone does not count. */
            if (g_no_floor[i]++) { g_too_low++; log_line("NO FLOOR: at %.2f %.2f %.2f", p->x, p->y, p->z); }
        } else {
            g_no_floor[i] = 0;
            keep_on_floor(p);
        }
    }
}

/* A script with the permission of the add-on makes one person after the other. */
static void update_script(Circle *c, int may, const Point *cj) {
    if (g_now < c->next) return;
    int close = hypotf(cj->x - c->x, cj->y - c->y) < 65;
    c->next = g_now + 100;
    if (may && close && !c->on && !c->ready) { /* the script loads its models first */
        c->ready = 1;
        c->next = g_now + 300;
        return;
    }
    c->ready = may && close;
    if (may && close && c->on < c->count) {
        c->handles[c->on] = make(&c->at[c->on]);
        changed(&c->at[c->on++], "of a script appears");
    } else if ((!may || !close) && c->on) {
        while (c->on) { changed(&c->at[--c->on], "of a script disappears"); unmake(c->handles[c->on]); }
    }
}

/* ---- the walk */
typedef struct { int seconds, most, customers, seen_spots, seen_full, room_spots, room_full, rooms_seen, rooms_empty; double sum; } Count;

static void count_life(Count *n, const Point *cj) {
    int now = people_of_places(is_from_home);
    n->seconds++;
    n->sum += now;
    if (now > n->most) n->most = now;
    if (now > most_people()) log_line("OVER: %d people", now);
    for (int i = 0; i < g_place_count; i++) {
        Place *p = &g_places[i];
        int inside = in_place_room(&p->room, cj, 0);
        if (!inside && distance_from(p, cj) > 25) continue;
        int seen = 0;
        for (int k = 0; k < p->guest_count; k++) {
            Point at = {p->guests[k].at.x, p->guests[k].at.y, p->room.low + 2.5f};
            if (p->guests[k].at.z > p->room.low + 4) at.z += 3;
            if (k >= people_at_this_hour(p)) continue;
            /* Guests who walk come and go, and between two visits nobody is in their place. */
            if (!p->guests[k].is_staff && p->ways && has_street(p)) continue;
            int here = p->guests[k].handle != 0;
            if (inside) { n->room_spots++; n->room_full += here; }
            else if (truly_seen(&at)) {
                seen = 1;
                n->seen_spots++;
                n->seen_full += here;
                if (!here) log_line("EMPTY: %s, model %d is missing, %.0f m away", p->name, p->guests[k].model, distance(&g_camera, &at));
            }
        }
        n->rooms_seen += seen;
        if (seen && !guests_here(p)) { n->rooms_empty++; log_line("DEAD: %s", p->name); }
    }
}

static void add_script(int place) {
    const Place *p = &g_places[place];
    if (!p->script.size) return;
    Circle *c = &g_own_scripts.list[g_own_scripts.count++];
    *c = (Circle){.x = p->room.middle.x, .y = p->room.middle.y, .count = p->script.size, .script = place};
    for (int k = 0; k < c->count; k++) c->at[k] = p->script.spots[k * p->script.spot_count / c->count];
}

/* One step of 50 ms of the world. */
static void step_world(const Point *cj, int old) {
    Circles *c = old ? &g_old : &g_sellers;
    for (int i = 0; i < c->count; i++) update_circle(&c->list[i], cj);
    for (int i = 0; i < g_shop_count; i++) update_shop(&g_shops[i], cj);
    update_street();
    update_walkers();
    for (int i = 0; !old && i < g_own_scripts.count; i++) update_script(&g_own_scripts.list[i], g_places[g_own_scripts.list[i].script].script.may_run, cj);
    if (!old) {
        int rays = g_rays;
        double start = now_ms(), in_rays = g_ray_ms;
        update_crowds();
        keep_guests_on_seats();
        g_own_ms += now_ms() - start - (g_ray_ms - in_rays);
        g_own_steps++;
        g_most_rays = g_rays - rays > g_most_rays ? g_rays - rays : g_most_rays;
    }
}

static void reset_world(unsigned seed) {
    g_start = g_now;
    memset(g_flags, 0x80, sizeof g_flags);
    memset(g_walks, 0, sizeof g_walks);
    memset(g_frozen, 0, sizeof g_frozen);
    srand(seed);
    g_customers_in_view = g_changes = g_in_view = g_far_in_view = g_rays = 0;
    g_nearest = 1e9f;
    g_visits = 0;
    for (int i = 0; i < g_shop_count; i++) { g_shops[i].next = 0; memset(g_shops[i].handles, 0, sizeof g_shops[i].handles); }
    memset(&g_own_scripts, 0, sizeof g_own_scripts);
    for (int i = 0; i < g_place_count; i++) add_script(i);
}

static Count walk(const char *way, unsigned seed, int old) {
    Count n = {0};
    Point *cj = position_of(g_player), at;
    float yaw = 0, stay, speed;
    int ticks = 0, first = 1;
    reset_world(seed);
    g_now += 100000;
    FILE *f = fopen(way, "r");
    if (!f) { printf("no %s\n", way); exit(2); }
    while (fscanf(f, "%f %f %f %f %f", &at.x, &at.y, &at.z, &stay, &speed) == 5) {
        if (first) { *cj = at; first = 0; }
        for (float left = stay; ; ticks++, g_now += STEP_MS) {
            float dx = at.x - cj->x, dy = at.y - cj->y, d = hypotf(dx, dy), step = speed * STEP_MS / 1000;
            if (d > step) { cj->x += dx / d * step; cj->y += dy / d * step; cj->z += (at.z - cj->z) * step / d; }
            else if ((left -= STEP_MS / 1000.0f) <= 0) break;
            float t = (float)ticks * STEP_MS / 1000, wanted = d > step ? atan2f(dy, dx) + 0.8f * sinf(t * 0.9f) * sinf(t * 0.23f) : yaw + 0.5f;
            yaw += fminf(fmaxf(remainderf(wanted - yaw, 6.2831853f), -0.12f), 0.12f) * (d > step ? 1 : 0.5f);
            g_look = (Point){cosf(yaw), sinf(yaw), 0};
            for (float back = 3.5f; ; back -= 0.5f) { /* the camera stays on CJ's side of a wall */
                g_camera = (Point){cj->x - g_look.x * back, cj->y - g_look.y * back, cj->z + 0.9f};
                if (back < 0.3f || ticks % 4 || is_clear(cj, &g_camera, 0)) break;
            }
            step_world(cj, old);
            if (ticks % (1000 / STEP_MS) == 0) count_life(&n, cj);
        }
    }
    fclose(f);
    return n;
}

static void print(const char *title, const Count *n) {
    printf("%s: %d s, at most %d people, %.1f on average\n", title, n->seconds, n->most, n->sum / n->seconds);
    printf("        %d changes, %d of them in view nearer than %.0f m (nearest %.1f m), %d in view farther away\n", g_changes, g_in_view, NEAREST_IN_VIEW, g_in_view ? g_nearest : 0, g_far_in_view);
}

/* ------------------------------------------------------------------------------------------------------------------ a day in a place */

static Place *place_named(const char *name) {
    for (int i = 0; i < g_place_count; i++)
        if (!_stricmp(g_places[i].name, name)) return &g_places[i];
    return NULL;
}

/* Where CJ stands in a room: a point of its ways inside it, where a body fits. */
static Point stand_in(const Place *p) {
    for (int i = 0; p->ways && i < p->ways->node_count; i++)
        if (in_place_room(&p->room, &p->ways->nodes[i], 0) && body_fits(&p->ways->nodes[i])) return p->ways->nodes[i];
    for (int i = 0; i < p->guest_count; i++)
        if (!p->guests[i].is_held && body_fits(&(Point){p->guests[i].at.x + 0.8f, p->guests[i].at.y, p->guests[i].at.z}))
            return (Point){p->guests[i].at.x + 0.8f, p->guests[i].at.y, p->guests[i].at.z};
    return p->guests[0].at;
}

static void day(const char *folder, const char *name, unsigned seed) {
    char path[MAX_PATH];
    Place *p = place_named(name);
    if (!p) { printf("no place %s\n", name); g_failed++; return; }
    g_town = near_part(&g_whole, p->room.middle.x, p->room.middle.y, 50);
    snprintf(path, sizeof path, "%s/day_%s.txt", folder, name);
    g_day = fopen(path, "w");
    g_day_place = p;
    reset_world(seed);
    Point *cj = position_of(g_player);
    *cj = stand_in(p);
    g_minute = 0;
    g_now += 100000;
    g_start = g_now;
    int short_lives = g_short_lives, through = g_through, low = g_too_low, seen = g_in_view, ticks = 0, here_sum = 0, most = 0, seated = 0, seat_wrong = 0, came = 0, left_ = 0, rays = g_rays;
    int by_hour[24] = {0};
    Doing was[MOST_IN_PLACE] = {0};
    char last[MOST_IN_PLACE][120] = {{0}};
    int same[MOST_IN_PLACE] = {0}, longest = 0;
    fprintf(g_day, "A day in %s. CJ stands at %.1f %.1f %.1f and looks around. Each minute: everybody who is there and what he does, \"...\" when it\n"
                   "is the same as a minute before. The indented lines are what the add-on writes into its log at that minute.\n\n", p->name, cj->x, cj->y, cj->z);
    double spent = 0;
    for (int minute = 0; minute < 1440; minute++) {
        g_minute = minute;
        for (int t = 0; t < 1000 / STEP_MS; t++, ticks++, g_now += STEP_MS) {
            float yaw = (float)ticks * 0.0035f + 0.6f * sinf((float)ticks * 0.0007f);
            g_look = (Point){cosf(yaw), sinf(yaw), 0};
            g_camera = (Point){cj->x - g_look.x * 0.4f, cj->y - g_look.y * 0.4f, cj->z + 0.7f};
            double start = now_ms();
            step_world(cj, 0);
            spent += now_ms() - start;
        }
        int here = 0;
        fprintf(g_day, "%02d:%02d ", minute / 60, minute % 60);
        for (int k = 0; k < p->guest_count; k++) {
            Guest *g = &p->guests[k];
            came += g->handle && g->doing == COMING && was[k] != COMING;
            left_ += g->handle && g->doing == LEAVING && was[k] != LEAVING;
            was[k] = g->handle ? g->doing : ABSENT;
            if (!g->handle) continue;
            const char *what = what_he_does(p, g);
            int fixed = g->stop >= 0 && p->ways->stops[g->stop].seated == 2; /* he cannot get up while CJ is in the room */
            same[k] = strcmp(last[k], what) || g->is_staff || fixed ? 0 : same[k] + 1;
            longest = same[k] > longest ? same[k] : longest;
            here++;
            fprintf(g_day, " | %s %d: %s%s", g->is_staff ? "staff" : "guest", g->model, what, strcmp(last[k], what) ? "" : " ...");
            snprintf(last[k], sizeof last[k], "%s", what);
            if (g->seated && g->doing == USING && g->use >= 0) {
                const Stop *s = stop_of(p, g);
                const Point *body = position_of(body_of(g->handle));
                const Clip *c = &USES[g->use].loops[0];
                float a = s->heading * 0.0174532925f;
                Point seat = {body->x - sinf(a) * c->ahead, body->y + cosf(a) * c->ahead, body->z + c->hips};
                seated++;
                if (hypotf(seat.x - s->at.x, seat.y - s->at.y) > 0.05f || fabsf(seat.z - s->hips) > 0.03f) seat_wrong++;
            }
        }
        fprintf(g_day, here ? "\n" : " | nobody\n");
        here_sum += here;
        by_hour[minute / 60] += here;
        most = here > most ? here : most;
    }
    int in_view = g_in_view - seen, steps_through = g_through - through, no_floor = g_too_low - low;
    fprintf(g_day, "\nThe things, and where people stand or sit there:\n");
    for (int i = 0; p->ways && i < p->ways->stop_count; i++) {
        const Stop *s = &p->ways->stops[i];
        fprintf(g_day, "    %s at %.1f %.1f %.1f%s%s\n", KIND_NAMES[s->kind], s->at.x, s->at.y, s->at.z, s->seated == 1 ? ", a seat" : s->seated ? ", a seat that nobody walks to" : "",
                s->guest >= 0 && s->guest < p->staff ? ", staff" : "");
    }
    fprintf(g_day, "\nPeople on average in each hour:");
    for (int h = 0; h < 24; h++) fprintf(g_day, " %d:%.1f", h, by_hour[h] / 60.0);
    fprintf(g_day, "\n%.1f people on average, at most %d. %d came in from the street, %d went out. %d steps through something, %d without a floor, "
                   "%d people appeared or vanished in view. %d tests of a line of sight.\n", here_sum / 1440.0, most, came, left_, steps_through, no_floor, in_view, g_rays - rays);
    fclose(g_day);
    g_day = NULL;
    printf("%-24s %4.1f people, at most %2d, %3d came in, %3d went out; %3d steps through something, %3d without a floor, %d in view; %4d min on a seat (%d not on it); %.3f ms\n",
           name, here_sum / 1440.0, most, came, left_, steps_through, no_floor, in_view, seated, seat_wrong, spent / ticks);
    check(!in_view && !seat_wrong, "nobody appears in view, and who sits, sits on his seat");
    check(g_short_lives - short_lives < 3, "nobody disappears soon after he appeared");
    printf("        a guest does the same thing for at most %d minutes\n", longest);
    check(longest < 300, /* the longest use takes 225 */ "no guest does the same thing for hours");
    check(!steps_through && !no_floor, "nobody walks through anything");
    free(g_town.list);
}

/* ------------------------------------------------------------------------------------------------------------------- the small shop */

static void box(Town *t, float x0, float y0, float z0, float x1, float y1, float z1) {
    const float c[8][3] = {{x0, y0, z0}, {x1, y0, z0}, {x1, y1, z0}, {x0, y1, z0}, {x0, y0, z1}, {x1, y0, z1}, {x1, y1, z1}, {x0, y1, z1}};
    const int faces[12][3] = {{0, 1, 2}, {0, 2, 3}, {4, 5, 6}, {4, 6, 7}, {0, 1, 5}, {0, 5, 4}, {1, 2, 6}, {1, 6, 5}, {2, 3, 7}, {2, 7, 6}, {3, 0, 4}, {3, 4, 7}};
    for (int i = 0; i < 12; i++) {
        float tri[9];
        for (int k = 0; k < 3; k++) memcpy(tri + 3 * k, c[faces[i][k]], sizeof c[0]);
        add_triangle(t, tri);
    }
}

/* A room of 8 x 6 m with its floor at 0 and a door in the south wall at x 1000. A counter with somebody behind it, a shelf at the west wall,
 * a table with a chair, and a wall to look at. Outside, the pavement and a point out of sight where people come from. */
static const char SHOP[] =
    "[General]\nPeople=1\nMostPeople=60\n%s%s"
    "[Place1]\nName=TestShop\nRoom=1000, 1000, 0, 4, 3, 0, 3\nOpening1=1000, 996.8, 0, -1, 0.6, 0.2\n"
    "Guest1=168, 4, 1, 1000, 1002.4, 1, 180, INT_SHOP, shop_cashier\n"
    "Guest2=15, 4, 0, 996.9, 1000, 1, 90, INT_SHOP, shop_loop\n"
    "Guest3=34, 4, 0, 1002.5, 1002.2, 1, 0, COP_AMBIENT, Coplook_think\n"
    "Guest4=61, 4, 0, 1002.5, 999.3, 0.94, 0, INT_OFFICE, OFF_Sit_Read, 1\n"
    "Guest5=198, 5, 0, 998.2, 999.6, 1, 270, PED, IDLE_chat\n"
    "Busy=5\nStaff=1\nShop=1000,1000, 1000,995.5,1, 30\nArrival1=1009,990,1\n"
    /* Two places where CJ never goes. Guests of the first one can come to the small shop, and the other one is in another part of the map. */
    "[Place2]\nName=NextTown\nRoom=1000, 1400, 0, 4, 3, 0, 3\nOpening1=1000, 1396.8, 0, -1, 0.6, 0.2\n"
    "Guest1=101, 4, 0, 999, 1400, 1, 0\nGuest2=102, 4, 0, 1000, 1400, 1, 0\nGuest3=103, 4, 0, 1001, 1400, 1, 0\nGuest4=104, 4, 0, 1002, 1400, 1, 0\n"
    "Guest5=105, 4, 0, 999, 1401, 1, 0\nGuest6=106, 4, 0, 1000, 1401, 1, 0\nGuest7=107, 4, 0, 1001, 1401, 1, 0\nGuest8=108, 5, 0, 1002, 1401, 1, 0\n"
    "[Place3]\nName=FarCity\nRoom=-2000, 1000, 0, 4, 3, 0, 3\nOpening1=-2000, 996.8, 0, -1, 0.6, 0.2\n"
    "Guest1=281, 4, 0, -2000, 1000, 1, 0\nGuest2=281, 5, 0, -2001, 1000, 1, 0\n";

static void build_shop(void) {
    static Triangle list[400];
    g_town = (Town){list, 0};
    box(&g_town, 970, 970, -0.2f, 1030, 1030, 0);                 /* floor and pavement */
    box(&g_town, 995.8f, 996.8f, 0, 999.4f, 997, 3);               /* south wall, left of the door */
    box(&g_town, 1000.6f, 996.8f, 0, 1004.2f, 997, 3);             /* and right of it */
    box(&g_town, 995.8f, 1003, 0, 1004.2f, 1003.2f, 3);            /* north */
    box(&g_town, 995.8f, 997, 0, 996, 1003, 3);                    /* west */
    box(&g_town, 1004, 997, 0, 1004.2f, 1003, 3);                  /* east */
    box(&g_town, 999, 1001.3f, 0, 1001, 1001.9f, 0.95f);           /* the counter */
    box(&g_town, 996, 998, 0, 996.5f, 1002, 2);                    /* the shelf */
    box(&g_town, 1002, 999.9f, 0.70f, 1003, 1000.7f, 0.74f);        /* the top of the table */
    box(&g_town, 1002.45f, 1000.25f, 0, 1002.55f, 1000.35f, 0.70f); /* its leg */
    box(&g_town, 1002.25f, 999.05f, 0.42f, 1002.75f, 999.55f, 0.45f); /* the seat of the chair */
}

/* The largest step up or down of somebody who sits down or gets up, beyond what is even over the time of the animation. */
static float g_jerk;
static void watch_seats(void) {
    static Doing was[MOST_IN_PLACE];
    static float height[MOST_IN_PLACE];
    Place *p = &g_places[0];
    for (int i = 0; i < p->guest_count; i++) {
        Guest *g = &p->guests[i];
        int moves = g->handle && (g->doing == SITTING_DOWN || g->doing == STANDING_UP);
        float z = moves ? position_of(body_of(g->handle))->z : 0;
        if (moves && was[i] == g->doing) g_jerk = fmaxf(g_jerk, fabsf(z - height[i]) - LIFT * STEP_MS / 1000);
        was[i] = moves ? g->doing : ABSENT;
        height[i] = z;
    }
}

static void step_shop(int ticks) {
    for (int i = 0; i < ticks; i++) {
        g_now += STEP_MS;
        if (g_now % 1000 < STEP_MS) g_minute = (g_minute + 1) % 1440;
        update_street();
        update_walkers();
        update_crowds();
        keep_guests_on_seats();
        watch_seats();
    }
}

/* Whether a guest does what fits his thing: his use belongs to its kind, and his animation to his use. */
static int fits_thing(const Place *p, const Guest *g) {
    const Stop *s = stop_of(p, g);
    if (!s || g->use < 0) return 1;
    const Use *u = &USES[g->use];
    if (u->kind != s->kind || !use_fits(g->use, s->file, p->ways->is_bar)) return 0;
    const char *anim = g_anim[g->handle >> 8];
    if (!*anim || g->doing != USING || game_time() >= g->clip_ends) return 1;
    if (u->first.name && !strcmp(anim, u->first.name)) return 1;
    if (u->last.name && !strcmp(anim, u->last.name)) return 1;
    for (int i = 0; i < MOST_LOOPS && u->loops[i].name; i++)
        if (!strcmp(anim, u->loops[i].name) || !strcmp(anim, for_person(&u->loops[i], 1)->name)) return 1;
    for (int i = 0; i < END_TALK_COUNT; i++)
        if (!strcmp(anim, END_TALK_CLIPS[i].name)) return 1;
    return !strcmp(anim, "SEAT_down") || !strcmp(anim, "SEAT_up") || strstr(anim, "Sit_In") || strstr(anim, "_180");
}

/* A seat without a free floor beside it: whoever sits there does not get up, and disappears only when CJ is not in the room. */
static void test_fixed_seat(Place *p) {
    Stop *table = &p->ways->stops[3];
    Point *cj = position_of(g_player), inside = *cj, camera = g_camera;
    int old = table->seated, got_up = 0, sat = 0, vanished = 0, last = 0;
    for (int i = 0; i < 20 * 600 && table->taken; i++) step_shop(1);
    table->seated = 2;
    *cj = (Point){1000, 940, 1};
    g_camera = (Point){1000, 938, 1.7f};
    g_look = (Point){0, -1, 0};
    for (int k = 1; k < p->guest_count; k++) if (p->guests[k].handle) disappear(p, &p->guests[k], 1);
    int short_lives = g_short_lives;
    for (int i = 0; i < 20 * 900; i++) {
        step_shop(1);
        for (int k = 1; k < p->guest_count; k++) {
            Guest *g = &p->guests[k];
            sat += g->handle && g->stop == 3 && g->doing == USING;
            got_up += g->handle && g->stop == 3 && g->doing == STANDING_UP;
        }
    }
    check(sat && !got_up && g_short_lives == short_lives, "nobody gets up from a seat without a free floor beside it, and nobody disappears soon after he appeared");
    for (int i = 0; i < 20 * 600 && !table->taken; i++) step_shop(1);
    *cj = inside;
    g_camera = camera;
    if (table->taken) {
        last = p->guests[table->taken - 1].handle;
        p->guests[table->taken - 1].done = 1;
        step_shop(20 * 5);
        vanished = !body_of(last);
    }
    check(last && !vanished, "nobody disappears from a seat while CJ is in the room");
    table->seated = old;
}

/* A shop where the wall is shut: nobody comes in, and when CJ is outside, the guests of the hour are there anyway. */
static void test_no_way(Place *p) {
    Ways *w = p->ways, old = *w;
    Point *cj = position_of(g_player), inside = *cj, camera = g_camera;
    for (int i = 0; i < w->node_count; i++)
        for (int k = 0; k < MOST_VERTICES; k++)
            if (w->outside[i] || k >= MOST_NODES) w->links[i][k] = w->links[k][i] = SHUT;
    for (int k = 1; k < p->guest_count; k++) if (p->guests[k].handle) disappear(p, &p->guests[k], 1);
    int came = 0;
    for (int i = 0; i < 20 * 300; i++) {
        step_shop(1);
        came |= guests_here(p) > 1;
    }
    check(!came, "without a way in, nobody appears in the room where CJ is");
    *cj = (Point){1000, 980, 1};
    g_camera = (Point){1000, 978, 1.7f};
    g_look = (Point){0, -1, 0};
    step_shop(20 * 60);
    check(guests_here(p) > 1, "and when CJ is outside, there are guests");
    *w = old;
    *cj = inside;
    g_camera = camera;
}

/* Two things with a wall between them, and a way from each to the street. */
static void test_indoors(void) {
    static Ways w;
    int a = add_stop(&w, &(Point){0, 0, 1}, 0, "", "", 0, 0, -1), b = add_stop(&w, &(Point){4, 0, 1}, 0, "", "", 0, 1, -1), street = add_node(&w, &(Point){2, -3, 1}, 1);
    Point path[MOST_PATH];
    open_link(&w, stop_vertex(&w, a), street);
    open_link(&w, stop_vertex(&w, b), street);
    w.links[stop_vertex(&w, a)][stop_vertex(&w, b)] = w.links[stop_vertex(&w, b)][stop_vertex(&w, a)] = SHUT;
    check(!find_path(&w, stop_vertex(&w, a), stop_vertex(&w, b), path, MOST_PATH, NULL) && find_path(&w, stop_vertex(&w, a), -1, path, MOST_PATH, NULL) == 1
          && find_path(&w, street, stop_vertex(&w, b), path, MOST_PATH, NULL) == 1, "nobody goes over the street from one thing to another");
}

/* Every other thing is in use, and somebody else uses the spot of this guest. */
static void test_own_spot(Place *p) {
    Ways *w = p->ways, old = *w;
    Guest *g = &p->guests[1], before = *g;
    g->handle = 0;
    g->next_look = 0;
    for (int i = p->staff; i < w->stop_count; i++) w->stops[i].taken = 5;
    int appeared = appear_somewhere(p, g, 1);
    check(!appeared, "nobody appears at his own spot while somebody else is there");
    if (appeared) { free_person(g->handle); unmake(g->handle); }
    *g = before;
    *w = old;
}

/* Models take time to load. We ask only for those of the people who come next, and give them back. */
static void test_models(Place *p) {
    int most = 0, came = 0;
    memset(g_model_asked, 0, sizeof g_model_asked);
    g_models_kept = 0;
    g_slow_models = 1;
    for (int k = 1; k < p->guest_count; k++) if (p->guests[k].handle) disappear(p, &p->guests[k], 1);
    int created = g_created;
    for (int i = 0; i < 20 * 900; i++) {
        step_shop(1);
        most = g_models_kept > most ? g_models_kept : most;
    }
    came = g_created - created;
    printf("        %d people came while models take time to load, and we asked for at most %d models at the same time\n", came, most);
    check(came > 5 && most <= p->guest_count - p->staff, "nobody asks for more models than there are guests who can come");
    g_slow_models = 0;
}

/* The game loads a save from an hour before: its clock goes back and all people are gone. */
static void test_load(Place *p) {
    step_shop(20 * 30);
    for (int k = 0; k < p->guest_count; k++)
        if (p->guests[k].handle) unmake(p->guests[k].handle);
    p->next_arrival = g_now + 20000;
    for (int k = 0; k < p->guest_count; k++) p->guests[k].next_look = g_now + LOOK_AGAIN_MS;
    g_now -= 3600000;
    step_shop(20 * 120);
    check(p->guests[0].handle && guests_here(p) > 1, "after an older save is loaded, the staff is there and guests come");
}

/* Two people who would look for an errand in the same frame. */
static void test_one_search(void) {
    Errand a = {0}, b = {0};
    int one = make(&(Point){1002, 998, 1}), two = make(&(Point){998, 998, 1}), first_rays = 0, second_rays = 0;
    for (int i = 0; i < 200; i++) {
        g_now += STEP_MS;
        int rays = g_rays;
        start_errand(&a, one, 0);
        first_rays += g_rays - rays;
        rays = g_rays;
        start_errand(&b, two, 0);
        second_rays += g_rays - rays;
    }
    check(first_rays && !second_rays, "only one person in a frame looks for an errand");
    unmake(one);
    unmake(two);
}

static void test_files(void) {
    int released = g_files_released;
    request_animations("BEACH");
    request_animations("BEACH");
    release_animations("BEACH");
    int early = g_files_released - released;
    release_animations("BEACH");
    check(!early && g_files_released == released + 1, "an animation file stays until the last place that uses it lets it go");
#ifndef OLD_CODE
    request_animations("BEACH");
    g_files_lost = 1;
    int requested = g_files_requested;
    for (int i = 0; i < 64; i++) keep_animations();
    check(g_files_requested > requested, "we ask again for a file that the game has thrown out");
    g_files_lost = 0;
    release_animations("BEACH");
#endif
}

static void test_uses(void) {
    int wrong = 0, shop = 0;
    for (int i = 0; i < USE_COUNT; i++) {
        if (USES[i].kind != TILL) continue;
        int pours = !strcmp(USES[i].name, "works behind the bar");
        wrong += pours != use_fits(i, "BAR", 1);
        wrong += pours && use_fits(i, "BAR", 0);
        shop += use_fits(i, "BAR", 0);
    }
    check(!wrong && shop, "only in a bar, somebody with the motions of a barman pours drinks");
}

static void units(int without) {
    char path[MAX_PATH], text[4096];
    printf("the small shop%s\n", without ? ", without visits and passers-by" : "");
    GetTempPathA(sizeof path - 30, path);
    strcat(path, "room_life_shop.ini");
    char busy[800] = "";
    for (int i = 1; i <= 10; i++) snprintf(busy + strlen(busy), sizeof busy - strlen(busy), "Busy%d=1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1\n", i);
    snprintf(text, sizeof text, SHOP, busy, without ? "Visits=0\nPassers=0\n" : "Passers=1\n");
    FILE *f = fopen(path, "w");
    fputs(text, f);
    fclose(f);
    build_shop();
    read_people_limit(path);
    read_crowds(path);
    reset_world(5);
    Place *p = &g_places[0];
    if (g_log)
        for (int s = 0; s < p->ways->stop_count; s++)
            printf("        stop %d: %s, seated %d, guest %d, staff %d, taken %d\n", s, KIND_NAMES[p->ways->stops[s].kind], p->ways->stops[s].seated, p->ways->stops[s].guest,
                   p->ways->stops[s].staff, p->ways->stops[s].taken);
    Point *cj = position_of(g_player);
    *cj = (Point){1003.4f, 1002.4f, 1};
    g_look = (Point){-0.7f, -0.7f, 0};
    g_camera = (Point){1003.6f, 1002.6f, 1.7f};
    g_minute = 600;
    g_now += 100000;
    step_shop(20 * 5);
    printf("        %d people are there after 5 s\n", guests_here(p));
    /* An hour of the game. The camera looks into the room from its north east corner and turns slowly. */
    int far_faces = 0, came = 0, left_ = 0, used_kinds[KIND_COUNT] = {0}, wrong_use = 0, serve_turns = 0, talked = 0, twins = 0, pinned = 0, sat = 0, stood_up = 0, turns_in_talks = 0;
    int through = g_through, low = g_too_low, in_view_before = g_in_view, released_before = g_released, deleted_before = g_deleted, max_here = 0, speaking[MOST_IN_PLACE] = {0};
    Doing was[MOST_IN_PLACE] = {0};
    for (int second = 0; second < 3600; second++) {
        float yaw = 3.93f + 0.8f * sinf((float)second * 0.01f);
        g_look = (Point){cosf(yaw), sinf(yaw), 0};
        step_shop(20);
        int here = guests_here(p);
        max_here = here > max_here ? here : max_here;
        for (int k = 0; k < p->guest_count; k++)
            for (int m = 0; m < k; m++) twins += p->guests[k].handle && p->guests[m].handle && p->guests[k].model == p->guests[m].model;
        for (int k = 0; k < p->guest_count; k++) {
            Guest *g = &p->guests[k];
            if (!g->handle) { was[k] = ABSENT; continue; }
            far_faces += g->model == 281;
            pinned += g->seated && (g->doing == COMING || g->doing == MOVING_ON || g->doing == LEAVING || (g->doing == USING && !g->is_staff && !stop_of(p, g)->seated));
            came += g->doing == COMING && was[k] != COMING;
            left_ += g->doing == LEAVING && was[k] != LEAVING;
            sat += g->doing == SITTING_DOWN && was[k] != SITTING_DOWN;
            stood_up += g->doing == STANDING_UP && was[k] != STANDING_UP;
            if (g->doing == USING && !g->is_staff) {
                used_kinds[stop_of(p, g)->kind]++;
                wrong_use += !fits_thing(p, g);
            }
            if (g->doing == TALKING) {
                talked++;
                turns_in_talks += was[k] == TALKING && g->speaks != speaking[k];
                speaking[k] = g->speaks;
            }
            if (g->is_staff && g->doing == SERVING && was[k] != SERVING && g->serves) {
                const Guest *guest = &p->guests[g->serves - 1];
                float wanted = heading_to(position_of(body_of(g->handle)), position_of(body_of(guest->handle)));
                serve_turns += fabsf(remainderf(g_turned_to[g->handle >> 8] - wanted, 360)) < 5;
            }
            was[k] = g->doing;
        }
    }
    printf("        in one hour: %d came in, %d went out, %d sat down, %d got up, at most %d people\n", came, left_, sat, stood_up, max_here);
    printf("        seconds at things: shelf %d, counter %d, table %d, goods %d, floor %d, wall or board %d\n", used_kinds[SHELF], used_kinds[COUNTER],
           used_kinds[TABLE_CHAIR], used_kinds[DISPLAY], used_kinds[FLOOR], used_kinds[WALL] + used_kinds[BOARD] + used_kinds[WINDOW]);
    printf("        %d times the staff turned to a guest at the counter, %d seconds of talks, %d changes of who talks\n", serve_turns, talked, turns_in_talks);
    int visits_ok = came >= 3 && left_ >= 3 && g_released - released_before >= 3 && g_in_view == in_view_before;
    check(without ? !visits_ok : visits_ok, without ? "without visits nobody comes in and goes out (the test of visits fails)"
                                                    : "guests come in through the door, use things and go out again as passers-by, unseen where they appear");
    check(without || g_deleted == deleted_before, "who leaves through the door is let go, not deleted");
    check(g_through == through && g_too_low == low, "nobody walks through anything or without a floor");
    check(!pinned, "nobody who stands or walks is held at a seat");
    check(!twins, "no two guests look the same");
    check(!far_faces, "nobody has the face of a guest from another part of the map");
    check(g_jerk <= 0, "who sits down or gets up rises and sinks evenly");
    check(!wrong_use, "every guest does what fits the thing that he uses");
    int actions_ok = used_kinds[SHELF] && used_kinds[COUNTER] && serve_turns > 0 && sat > 0 && stood_up > 0;
    check(without ? !actions_ok : actions_ok, without ? "without visits nobody pays or sits down (the test of actions fails)"
                                                      : "they pay at the counter, take things from the shelf, sit down at the table and get up, and the staff turns to them");
    if (!without) check(talked > 0 && turns_in_talks > 0, "two guests talk face to face, and they take turns");

    /* CJ at the counter: the clerk turns to him, and back to his work when he goes. */
    Guest *clerk = &p->guests[0];
    *cj = (Point){1000, 1000.9f, 1};
    for (int i = 0; i < 20 * 60 && clerk->doing != WATCHING_CJ; i++) step_shop(1);
    step_shop(2);
    float to_cj = heading_to(position_of(body_of(clerk->handle)), cj);
    int looks = clerk->doing == WATCHING_CJ && fabsf(remainderf(g_turned_to[clerk->handle >> 8] - to_cj, 360)) < 5;
    *cj = (Point){1003.4f, 1002.4f, 1};
    step_shop(20 * 3);
    int back = clerk->doing != WATCHING_CJ && fabsf(remainderf(g_turned_to[clerk->handle >> 8] - clerk->heading, 360)) < 5;
    check(looks && back, "when CJ comes to the counter, the clerk looks at him, and turns back when he goes");

    /* One owner: a script that holds people on its seats does not take one of ours who sits there. */
    Guest *sitter = NULL;
    for (int i = 0; i < 20 * 600 && !sitter; i++) {
        step_shop(1);
        for (int k = 0; k < p->guest_count && !sitter; k++)
            if (p->guests[k].handle && p->guests[k].seated && p->guests[k].doing == USING) sitter = &p->guests[k];
    }
    if (sitter) {
        OwnScript s = {.name = "test", .size = 1, .may_run = 1, .chair_count = 1};
        s.chairs[0].at = *position_of(body_of(sitter->handle));
        hold_on_chairs(&s, 0);
        check(!s.chairs[0].handle && owner_of(sitter->handle) == PLACE_OWNS, "a seat of a script does not take somebody who belongs to a place");
    } else printf("skipped: nobody sat when we tested the owners\n");
    check(!take_person(clerk->handle, HOME_OWNS) && take_person(clerk->handle, PLACE_OWNS), "nobody gets a second owner");

    /* Missions: nobody comes in or goes out. */
    for (int i = 0, moving = 1; i < 20 * 600 && moving; i++) {
        moving = 0;
        for (int k = 0; k < p->guest_count; k++) moving |= p->guests[k].handle && (p->guests[k].doing == COMING || p->guests[k].doing == LEAVING || p->guests[k].after == LEAVING);
        if (moving) step_shop(1);
    }
    g_mission = 1;
    int created = g_created, released = g_released;
    step_shop(20 * 600);
    check(g_created == created && g_released == released, "in a mission, nobody comes in from the street or goes out");
    g_mission = 0;

    /* Passers-by: one who walks past near the door goes in instead of a new guest, and one with a task of his own does not. */
    if (!without) {
        for (int k = 0; k < p->guest_count; k++) {
            Guest *g = &p->guests[k];
            if (g->handle && !g->is_staff) disappear(p, g, 1);
            g->is_out = 0;
        }
        int busy = make(&(Point){1001, 994, 1}), idle = make(&(Point){999, 993.5f, 1});
        g_bodies[busy >> 8][MADE_BY_AT] = g_bodies[idle >> 8][MADE_BY_AT] = BY_THE_GAME;
        g_busy_task[busy >> 8] = 1;
        p->next_arrival = 0;
        int before = g_created, passers_before = g_mission_people, took = 0;
        for (int i = 0; i < 20 * 300 && !took; i++) {
            *position_of(g_bodies[busy >> 8]) = (Point){1001, 994, 1}; /* the street does not move them in this test */
            if (g_bodies[idle >> 8][MADE_BY_AT] == BY_THE_GAME) *position_of(g_bodies[idle >> 8]) = (Point){999, 993.5f, 1};
            step_shop(1);
            for (int k = 0; k < p->guest_count; k++) took |= p->guests[k].handle == idle && p->guests[k].was_passer;
        }
        int never_busy = 1;
        for (int k = 0; k < p->guest_count; k++) never_busy &= p->guests[k].handle != busy;
        printf("        %d people were created while we waited for him\n", g_created - before);
        check(took && never_busy && owner_of(idle) == PLACE_OWNS && g_mission_people == passers_before + 1, "a passer-by at the door goes in as a guest, and one with a task of his own does not");
        int released_now = g_released, deleted_now = g_deleted;
        for (int i = 0; i < 20 * 1200 && g_bodies[idle >> 8][MADE_BY_AT] == BY_A_SCRIPT; i++) step_shop(1);
        check(g_released > released_now && g_deleted == deleted_now && g_bodies[idle >> 8][MADE_BY_AT] == BY_THE_GAME, "when he leaves, he is a passer-by again");
        int came_back = 0;
        for (int i = 0; i < 20 * 120; i++) {
            *position_of(g_bodies[idle >> 8]) = (Point){999, 993.5f, 1};
            step_shop(1);
            came_back |= g_bodies[idle >> 8][MADE_BY_AT] == BY_A_SCRIPT;
        }
        check(!came_back, "who has just left does not come in again as a passer-by");
        test_fixed_seat(p);
        test_no_way(p);
        test_own_spot(p);
        test_one_search();
        test_files();
        test_models(p);
        test_load(p);
    }
}

static void all_places(void) {
    static Triangle floor[24];
    int none = 0, wrong_seats = 0, seats = 0, came = 0, came_places = 0, streets = 0, short_lives = g_short_lives;
    double spent = 0, most = 0;
    long updates = 0;
    g_minute = 1080;
    for (int i = 0; i < g_place_count; i++) {
        Place *p = &g_places[i];
        if (!p->guest_count) continue;
        float z = p->guests[p->staff < p->guest_count ? p->staff : 0].at.z - 1, x = p->room.middle.x, y = p->room.middle.y;
        for (int k = 0; k < p->guest_count; k++) if (!p->guests[k].is_held) z = p->guests[k].at.z - 1;
        g_town = (Town){floor, 0};
        box(&g_town, x - 60, y - 60, z - 0.2f, x + 60, y + 60, z);
        for (int k = 0; k < g_place_count; k++) memset(g_places[k].script.chairs, 0, sizeof g_places[k].script.chairs);
        reset_world((unsigned)i);
        g_now += 100000;
        g_start = g_now;
        *position_of(g_player) = (Point){x, y, z + 1};
        g_camera = (Point){x, y, z + 1.7f};
        int in = 0, here = 0;
        Doing was[MOST_IN_PLACE] = {0};
        for (int t = 0; t < 180 * 20; t++, g_now += STEP_MS) {
            g_look = (Point){cosf((float)t * 0.01f), sinf((float)t * 0.01f), 0};
            update_street();
            update_walkers();
            double start = now_ms();
            update_crowds();
            keep_guests_on_seats();
            double took = now_ms() - start;
            spent += took;
            most = fmax(most, took);
            updates++;
            for (int k = 0; k < p->guest_count; k++) {
                const Guest *g = &p->guests[k];
                here += g->handle != 0;
                in += g->handle && g->doing == COMING && was[k] != COMING;
                was[k] = g->handle ? g->doing : ABSENT;
                if (!g->handle || g->is_staff || g->doing != USING || !g->seated) continue;
                const Stop *s = stop_of(p, g);
                const Clip *c = &USES[g->use].loops[0];
                const Point *body = position_of(body_of(g->handle));
                float a = s->heading * 0.0174532925f;
                seats++;
                wrong_seats += hypotf(body->x - sinf(a) * c->ahead - s->at.x, body->y + cosf(a) * c->ahead - s->at.y) > 0.05f || fabsf(body->z + c->hips - s->hips) > 0.03f;
            }
        }
        streets += can_come_in(p) && p->guest_count > p->staff;
        came += in;
        came_places += in > 0;
        none += !here;
        if (!here) printf("        nobody in %s\n", p->name);
    }
    printf("        %d people came in, in %d of %d places with guests and a street. %d places had nobody.\n", came, came_places, streets, none);
    printf("        our part of a frame: %.4f ms on average, at most %.2f ms, with few triangles in the world\n", spent / updates, most);
    check(came_places > streets * 9 / 10, "people come in from the street almost everywhere");
    check(!none, "no place is empty in the evening");
    check(seats && !wrong_seats, "everybody on a seat is exactly there");
    check(g_short_lives == short_lives, "nobody disappears soon after he appeared");
}

static void test_choice(void) {
    printf("choices\n");
    srand(3);
    Mind m;
    new_mind(&m);
    int ids[6] = {0, 1, 2, 3, 4, 5}, repeated = 0, hungry_eats = 0, full_eats = 0;
    float gives[6][NEED_COUNT] = {{1, 0, 0, 0, 0, 0}, {0, 1, 0, 0, 0, 0}, {0, 0, 1, 0, 0, 0}, {0, 0, 0, 1, 0, 0}, {0, 0, 0, 0, 1, 0}, {0, 0, 0, 0, 0, 1}};
    for (int i = 0; i < 2000; i++) {
        grow_needs(&m, (i * 7) % 1440);
        int k = choose_action(&m, ids, (const float (*)[NEED_COUNT])gives, 6);
        repeated += did_lately(&m, ids[k]);
        did_action(&m, ids[k], gives[k]);
    }
    check(!repeated, "nobody repeats one of his last three actions while he has others");
    for (int i = 0; i < 1000; i++) {
        Mind a;
        new_mind(&a);
        a.need[HUNGER] = 1;
        hungry_eats += choose_action(&a, ids, (const float (*)[NEED_COUNT])gives, 6) == 0;
        a.need[HUNGER] = 0;
        full_eats += choose_action(&a, ids, (const float (*)[NEED_COUNT])gives, 6) == 0;
    }
    printf("        of 1000, the hungry eat %d times, and the full %d times\n", hungry_eats, full_eats);
    check(hungry_eats > 3 * full_eats, "needs decide what somebody does");
    int different = 0, first = -1;
    for (int i = 0; i < 50; i++) {
        Mind a;
        new_mind(&a);
        int k = choose_action(&a, ids, (const float (*)[NEED_COUNT])gives, 6);
        if (first < 0) first = k;
        different += k != first;
    }
    check(different > 10, "two people with their own tables choose differently");
}

int main(int argc, char **argv) {
    setvbuf(stdout, NULL, _IONBF, 0);
    if (argc >= 2 && !strcmp(argv[1], "--units")) {
        int without = argc > 2 && !strcmp(argv[2], "--without");
        g_log = getenv("ROOM_LOG") != NULL;
        if (!without) {
            test_choice();
            test_indoors();
            test_uses();
        }
        units(without);
        printf("%d failed\n", g_failed);
        return g_failed != 0;
    }
    if (argc == 3 && !strcmp(argv[2], "--all")) {
        read_people_limit(argv[1]);
        read_crowds(argv[1]);
        all_places();
        printf("%d failed\n", g_failed);
        return g_failed != 0;
    }
    if (argc < 4) return 2;
    g_whole = g_town = load(argv[2], "town.bin");
    g_sellers = circles(argv[2], "osa_new.txt");
    g_old = circles(argv[2], "osa_old.txt");
    read_shops(argv[2]);
    read_people_limit(argv[1]);
    read_crowds(argv[1]);
    printf("%d places with people\n", g_place_count);
    if (!strcmp(argv[3], "--day")) {
        for (int i = 5; i < argc; i++) day(argv[4], argv[i], (unsigned)i);
        printf("%d failed\n", g_failed);
        return g_failed != 0;
    }
    int log = getenv("ROOM_LOG") != NULL;
    for (int i = 3; i < argc; i++) {
        g_log = 0;
        printf("\n%s\n", argv[i]);
        Count before = walk(argv[i], (unsigned)i, 1);
        print("before", &before);
        printf("        %d customers, %d of them created in view\n", g_visits, g_customers_in_view);
        g_left = 0;
        g_errands = g_through = g_too_low = 0;
        g_log = log;
        g_most_rays = g_own_steps = 0;
        g_own_ms = 0;
        int rays = g_rays;
        Count now = walk(argv[i], (unsigned)i, 0);
        print("now", &now);
        printf("        %d customers, %d of them created in view\n", g_visits, g_customers_in_view);
        printf("        in the room of CJ, %d of %d of those who stay were there. Of those that he could see within 25 m from outside, %d of %d.\n", now.room_full, now.room_spots, now.seen_full, now.seen_spots);
        printf("        Of the rooms that he looked into, %d of %d had nobody.\n", now.rooms_empty, now.rooms_seen);
        printf("        %.1f tests of a line of sight in a second\n", (double)(g_rays - rays) / now.seconds);
        printf("        at most %d of them in one frame. The rest of our code takes %.4f ms in a frame on average.\n", g_most_rays, g_own_ms / g_own_steps);
        printf("        %d ways of people, %d steps through something, %d without a floor\n", g_errands, g_through, g_too_low);
        printf("        %d visitors went out\n", g_left);
        check(g_errands > 0 && !g_through && !g_too_low, "people do things in the rooms, and never walk through anything");
        check(!g_customers_in_view, "Open San Andreas creates no customer in view");
        check(now.most <= most_people(), "never more people than the limit");
        check(!g_in_view || g_nearest > TOO_CLOSE, "nobody appears or disappears close in view");
        check(now.room_full >= now.room_spots * 0.95, "the room of CJ is full");
    }
    g_log = 0;
    int brought = g_brought;
    g_mission = 1;
    walk(argv[argc - 1], 1, 0);
    check(brought && g_brought == brought, "passers-by are brought, but not in a mission");
    printf("%d failed\n", g_failed);
    return g_failed != 0;
}
