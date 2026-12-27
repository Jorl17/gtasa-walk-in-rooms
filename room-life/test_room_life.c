/* Tests the music and the people with a simple world in the place of the game.
 *     test_room_life.exe [LiveTrafficRadio.SA.asi] [settings file]
 * The radio mod is only read, to see that our functions get into its import table. With a settings file, for example one that build.py
 * wrote, the people of its homes live for two days, instead of those of the small house below. */
#include "music.c"
#include "life.c"
#include "errand.c"
#include "choice.c"
#include "owner.c"
#include "person.c"
#include "room.c"
#include "settings.c"
#include "film.c"
#include "times.c"
#undef SEEN_FROM
#include "turn.c"
#include <stdarg.h>

static int failed;
static void check(int ok, const char *what) {
    printf("%s  %s\n", ok ? "ok    " : "FAILED", what);
    failed += !ok;
}

/* ---- the world */
#define SLOTS 32
typedef struct { uint8_t raw[PERSON_SIZE]; } Body;
static Body g_bodies[SLOTS];
static uint8_t g_body_flags[SLOTS], g_things[SLOTS][OBJECT_SIZE], g_thing_flags[SLOTS];
static Pool g_people = {(uint8_t *)g_bodies, g_body_flags, SLOTS}, g_objects = {(uint8_t *)g_things, g_thing_flags, SLOTS};
static float g_matrices[2][SLOTS][16];
static struct { Point to; int walks, frozen, health; char motion[24]; } g_minds[SLOTS];
static Point g_cj = {0, -200, 1}, g_camera = {0, -203, 2};
static float g_cj_heading;
static uint32_t g_now = 1000;
static int g_minute = 360, g_scene, g_mission, g_driving, g_slider = 64, g_yes, g_no, g_shoots, g_sees_all;
static int g_created, g_released, g_fled, g_seen_change, g_same_motion, g_off_line, g_helps;
static char g_help[200];
int32_t results[MOST_RESULTS];

uint32_t game_time(void) { return g_now; }
int game_minute(void) { return g_minute; }
int in_cutscene(void) { return g_scene; }
int on_mission(void) { return g_mission; }
static int g_near_mission;
int mission_runs(const char *script) { return g_near_mission && *script; }
int player_drives(void) { return g_driving; }
const Point *player_position(void) { return &g_cj; }
float player_heading(void) { return g_cj_heading; }
const Point *camera_position(void) { return &g_camera; }
int radio_volume(void) { return g_slider; }
int pressed_yes(void) { return g_yes; }
int pressed_no(void) { return g_no; }
void show_help(const char *text) { g_helps++; strcpy(g_help, text); }
Pool *people(void) { return &g_people; }
Pool *objects(void) { return &g_objects; }
Point *position_of(uint8_t *thing) { return (Point *)(void *)(*(uint8_t **)(thing + 0x14) + 0x30); }
void put_exactly(uint8_t *thing, const Point *at) { *position_of(thing) = *at; }
float heading_of(uint8_t *thing) { const float *m = *(const float **)(thing + 0x14); return atan2f(m[1], m[0]) * 57.29578f; }
uint8_t *thing_of(Pool *pool, uint32_t size, int handle) {
    return handle > 0 && handle >> 8 < pool->size && pool->flags[handle >> 8] == (uint8_t)handle ? pool->things + (uint32_t)(handle >> 8) * size : NULL;
}
float distance(const Point *a, const Point *b) { return sqrtf((a->x - b->x) * (a->x - b->x) + (a->y - b->y) * (a->y - b->y) + (a->z - b->z) * (a->z - b->z)); }
static int g_quiet;
void log_line(const char *format, ...) {
    va_list args;
    if (g_quiet) return;
    va_start(args, format);
    printf("        ");
    vprintf(format, args);
    printf("\n");
    va_end(args);
}
/* The camera sees what is less than 12 m away, unless a test wants another answer. */
static int g_window_test; /* the south wall at y 497 and its inner side at 497.3 stop every look, and the other wall at 503 */
int clear_view(const Point *from, const Point *to) {
    if (g_window_test) return !(fminf(from->y, to->y) < 497.15f && fmaxf(from->y, to->y) > 497.15f) && !(fminf(from->y, to->y) < 503 && fmaxf(from->y, to->y) > 503);
    return g_sees_all || distance(from, to) < 12;
}

/* For errands: a room of 14 x 14 m around 500, 500 with its floor at 0, walls, a table 0.8 m high at x 502 to 503 and a stair from y 502. */
static int in_solid(float x, float y, float z) {
    return z < 0 || fabsf(x - 500) > 7 || fabsf(y - 500) > 7 || (x > 502 && x < 503 && z < 0.8f) || (y > 502 && z < (y - 502) * 0.6f);
}
int clear_way(const Point *from, const Point *to) {
    for (int i = 0; i <= 200; i++) {
        float t = (float)i / 200;
        if (in_solid(from->x + (to->x - from->x) * t, from->y + (to->y - from->y) * t, from->z + (to->z - from->z) * t)) return 0;
    }
    return 1;
}

static int make(Pool *pool, uint32_t size, int which, int model, Point at) {
    for (int i = 0; i < SLOTS; i++) {
        uint8_t *flags = (uint8_t *)pool->flags, *thing = pool->things + (uint32_t)i * size;
        if (!(flags[i] & 0x80)) continue;
        flags[i] = (uint8_t)((flags[i] + 1) & 0x7F);
        *(float **)(thing + 0x14) = g_matrices[which][i];
        *(int16_t *)(thing + MODEL_AT) = (int16_t)model;
        *(uint32_t *)(thing + FLAGS_AT) = IS_VISIBLE;
        g_matrices[which][i][0] = 1;
        g_matrices[which][i][1] = 0;
        *position_of(thing) = at;
        return i << 8 | flags[i];
    }
    return -1;
}
static void unmake(Pool *pool, int handle) { ((uint8_t *)pool->flags)[handle >> 8] |= 0x80; }
static void seen(const Point *at) { if (distance(&g_camera, at) < 12 || g_sees_all) g_seen_change++; }

int command(enum Command number, const char *types, ...) {
    double f[8] = {0};
    int n[8] = {0}, k = 0;
    const char *s = "";
    va_list args;
    va_start(args, types);
    for (const char *t = types; *t; t++, k++) {
        if (*t == 'i') n[k] = va_arg(args, int);
        else if (*t == 'f') f[k] = va_arg(args, double);
        else if (*t == 's') { const char *text = va_arg(args, const char *); if (!*s) s = text; }
    }
    va_end(args);
    int slot = n[0] >> 8;
    switch (number) {
    case CREATE_CHAR: {
        Point at = {(float)f[2], (float)f[3], (float)f[4] + 1};
        seen(&at);
        g_created++;
        results[0] = make(&g_people, PERSON_SIZE, 0, n[1], at);
        memset(&g_minds[results[0] >> 8], 0, sizeof g_minds[0]);
        g_minds[results[0] >> 8].health = 100;
        break;
    }
    case DELETE_CHAR: if (n[0]) seen(position_of(thing_of(&g_people, PERSON_SIZE, n[0]))); unmake(&g_people, n[0]); break;
    case RELEASE_CHAR: g_released++; unmake(&g_people, n[0]); break;
    case CREATE_OBJECT: results[0] = make(&g_objects, OBJECT_SIZE, 1, n[0], (Point){(float)f[1], (float)f[2], (float)f[3]}); break;
    case DELETE_OBJECT: unmake(&g_objects, n[0]); break;
    case GET_CHAR_HEALTH: results[0] = g_minds[slot].health; break;
    case IS_CHAR_DEAD: return g_minds[slot].health <= 0;
    case SET_CHAR_HEADING: { float a = (float)f[1] * 0.0174532925f; g_matrices[0][slot][0] = cosf(a); g_matrices[0][slot][1] = sinf(a); break; }
    case FREEZE_CHAR_POSITION: g_minds[slot].frozen = n[1]; break;
    case TASK_GO_STRAIGHT_TO_COORD:
        g_minds[slot].to = (Point){(float)f[1], (float)f[2], (float)f[3]};
        g_minds[slot].walks = 1;
        g_minds[slot].motion[0] = 0;
        if (g_minds[slot].frozen || n[5] != NEVER_WARP) { failed++; printf("FAILED  a person walks while he is held, or can be moved by the game\n"); }
        break;
    case TASK_PLAY_ANIM:
        g_minds[slot].walks = 0;
        snprintf(g_minds[slot].motion, sizeof g_minds[slot].motion, "%s", n[4] ? s : "");
        break;
    case TASK_SMART_FLEE_CHAR: g_fled++; break;
    case GET_SCRIPT_TASK_STATUS: results[0] = g_minds[slot].walks ? 1 : TASK_FINISHED; break;
    case IS_CHAR_SHOOTING: return g_shoots;
    default: break;
    }
    return 1;
}

/* ---- the screen */
static char g_shown[32];
static int g_changes, g_bright, g_loaded = 1;
int set_screen(int model, const char *texture, uint8_t brightness) {
    if (model != 12345 || !g_loaded) return 0;
    if (strcmp(g_shown, texture)) g_changes++;
    strcpy(g_shown, texture);
    g_bright = brightness;
    return 1;
}

/* ---- machines */
static int g_running;
static float g_machine_loud;
DWORD start_sample(HMODULE bass, int bank, int index, float speed) { (void)bass; g_running = bank == 36 && index == 1 && speed == 0.75f; return 77; }
void stop_sample(HMODULE bass, DWORD channel) { (void)bass; (void)channel; g_running = 0; }
void set_sample(HMODULE bass, DWORD channel, float volume, float side) { (void)bass; (void)channel; (void)side; g_machine_loud = volume; }
float side_of_camera(const Point *at) { (void)at; return 0; }
static uint8_t g_blade[8];
static int g_turned, g_blade_here = 1;
int is_building(const uint8_t *thing, int model, const Point *at) { (void)at; return g_blade_here && thing == g_blade && model == 18181; }
uint8_t *find_building(int model, const Point *at) { return is_building(g_blade, model, at) ? g_blade : NULL; }
void turn_thing(uint8_t *thing, int axis, float degrees) { (void)degrees; g_turned += thing == g_blade && axis == 0; }

static float off_line(const Home *h, const Point *p) {
    float best = 1e9f;
    for (int i = 0; i < h->link_count + h->spot_count + h->away_count; i++) {
        Point a, b;
        if (i < h->link_count) { a = h->points[h->links[i][0]]; b = h->points[h->links[i][1]]; }
        else if (i < h->link_count + h->spot_count) { const Spot *s = &h->spots[i - h->link_count]; a = h->points[s->point]; b = stand_point(s); }
        else { a = h->points[h->street]; b = h->away[i - h->link_count - h->spot_count]; }
        float dx = b.x - a.x, dy = b.y - a.y, t = ((p->x - a.x) * dx + (p->y - a.y) * dy) / (dx * dx + dy * dy + 1e-6f);
        t = t < 0 ? 0 : t > 1 ? 1 : t;
        best = fminf(best, hypotf(p->x - a.x - t * dx, p->y - a.y - t * dy));
    }
    return best;
}

/* 50 ms of the game. A minute there takes a second. */
static void tick(void) {
    static int part;
    g_now += 50;
    if (++part % 20 == 0) g_minute = (g_minute + 1) % 1440;
    for (int i = 0; i < SLOTS; i++) {
        if (g_body_flags[i] & 0x80) continue;
        Point *p = position_of(g_bodies[i].raw);
        float dx = g_minds[i].to.x - p->x, dy = g_minds[i].to.y - p->y, d = hypotf(dx, dy);
        if (g_minds[i].walks) {
            if (d < 0.1f) g_minds[i].walks = 0;
            else { p->x += dx / d * 0.07f; p->y += dy / d * 0.07f; }
            for (int h = 0; h < g_home_count; h++)
                for (int k = 0; k < g_homes[h].person_count; k++)
                    if (g_homes[h].people[k].handle >> 8 == i && g_homes[h].people[k].handle && off_line(&g_homes[h], p) > 0.6f) g_off_line++;
        }
        for (int j = 0; j < i; j++)
            if (!(g_body_flags[j] & 0x80) && g_minds[i].motion[0] && !strcmp(g_minds[i].motion, g_minds[j].motion)) g_same_motion++;
    }
    update_life();
    update_music(0.05f);
}
static void run(int seconds) { for (int i = 0; i < seconds * 20; i++) tick(); }
static int living(void) { int n = 0; for (int i = 0; i < SLOTS; i++) n += !(g_body_flags[i] & 0x80); return n; }

static const char HOUSE[] =
    "[General]\nMusicVolume=1\n"
    "[Home1]\nName=TestHouse\nCentre=0, 0, 1, 60\n"
    "Point1=0,-8,1\nPoint2=0,-3,1\nPoint3=0,0,1\nPoint4=4,0,1\nPoint5=-4,0,1\nLinks=1-2, 2-3, 3-4, 3-5\nStreet=1\nOutdoors=1\nMissions=CASINO2, QUARRY\nAway1=30,-10,1\nAway2=-30,-10,1\n"
    "Spot1=4, 5,1,1, 180, 0.1, sit\nSpot2=4, 5,-1,1, 0, 0, at_table\nSpot3=5, -5,1,1, 90, 0, wash\nSpot4=5, -5,-2,1, 0, -0.1, sleep_left\nSpot5=5, -6,-2,1, 0, 0, sleep_right\n"
    "Person1=158, 4\nDay1=6:3, 8:out, 17:1|2, 22:4\nPerson2=196, 5\nDay2=7:3|1, 12:1|2, 22:5\n"
    "[Music1]\nName=TestHouse\nThing=radio\nPoint=0,0,1\nStation=2\nHours=8,20\nVolume=0.5\nReach=14\nRoom=0,0,0, 6,3, 0,3\nDoor1=1500, 0,-3,0, 0\n"
    "[Music2]\nName=Wrong\nPoint=0,0,1\nStation=12\nHours=8,20\nRoom=0,0,0, 6,3, 0,3\n"
    "[Music3]\nName=TestHouse\nThing=headphones\nHeadphones=1\nPoint=-5,2,1\nStation=6\nHours=0,24\nVolume=0.6\nRoom=0,0,0, 6,3, 0,3\n"
    "[Music4]\nName=Sawmill\nThing=saw\nSample=36, 1, 0.75\nPoint=20,0,1\nHours=7,12,13,17\nVolume=0.5\nRoom=20,0,0, 6,3, 0,3\n"
    "[Turn1]\nModel=18181\nPoint=20,0,1\nTurn=x, 1300\nHours=7,12,13,17\n[Turn2]\nModel=5\nPoint=0,0,0\nTurn=z, 90\n"
    "[Film1]\nName=Cinema\nModel=12345\nScreen=0,0,2\nLight=0,2,2,9\nStill1=one, 2, 90,90,120\nStill2=two, 3, 255,200,150\n[Film2]\nModel=5\nScreen=0,0,0\nLight=0,0,0,1\n"
    "[Home2]\nName=Wrong\nCentre=0,0,0,10\nPoint1=0,0,0\nLinks=1-9\n";

/* ---- the radio */
static float g_loud[4], g_cut;
static int g_station_set, g_has;

static BOOL WINAPI fake_attribute(DWORD c, DWORD a, float v) { if (a == ATTRIBUTE_VOLUME) g_loud[c] = v; return TRUE; }
static BOOL WINAPI fake_position(DWORD c, const Point *p, const Point *d, const Point *v) { (void)c; (void)p; (void)d; (void)v; return TRUE; }
static DWORD WINAPI fake_effect(DWORD c, DWORD k, int p) { (void)p; return k == EFFECT_FILTER ? c + 100 : 0; }
static BOOL WINAPI fake_parameters(DWORD e, const void *p) { (void)e; g_cut = ((const Filter *)p)->centre; return TRUE; }
static uint8_t __cdecl fake_set(void *t, int s, int o) { (void)o; g_station_set = s; g_has = t != NULL; return 1; }
static uint8_t __cdecl fake_remove(void *t) { (void)t; g_has = 0; return 1; }
static uint8_t __cdecl fake_has(void *t) { (void)t; return (uint8_t)g_has; }

/* What Live Traffic Radio does in each frame with the sound of our thing. */
static void radio_frame(DWORD channel) {
    const Point at = {0, 1, 0};
    our_set_attribute(channel, ATTRIBUTE_VOLUME, 0.9f);
    our_set_position(channel, &at, NULL, NULL);
}
static void hear(int seconds) { for (int i = 0; i < seconds * 20; i++) { tick(); if (g_has) radio_frame(1); } }
static void stand(float x, float y) { g_cj = (Point){x, y, 1}; g_camera = (Point){x, y, 1.6f}; }

static void test_music(const char *radio_file) {
    printf("music\n");
    HMODULE radio = radio_file ? LoadLibraryExA(radio_file, NULL, DONT_RESOLVE_DLL_REFERENCES) : NULL;
    if (radio) {
        replace(import_of(radio, "BASS_ChannelSetAttribute"), (void *)fake_attribute);
        replace(import_of(radio, "BASS_ChannelSet3DPosition"), (void *)fake_position);
        replace(import_of(radio, "BASS_ChannelSetFX"), (void *)fake_effect);
        replace(import_of(radio, "BASS_FXSetParameters"), (void *)fake_parameters);
        check(connect_radio() && *import_of(radio, "BASS_ChannelSetAttribute") == (void *)our_set_attribute && g_set_position == fake_position,
              "our functions are in the import table of the real Live Traffic Radio");
    } else {
        printf("        no radio mod given, so there is no music to test\n");
        return;
    }
    g_set_station = fake_set;
    g_remove_radio = fake_remove;
    g_has_radio = fake_has;
    g_bass = radio;
    check(music_count() == 3, "a station of the player's own files is refused");
    int door = make(&g_objects, OBJECT_SIZE, 1, 1500, (Point){0, -3, 0}) >> 8;
    our_set_attribute(3, ATTRIBUTE_VOLUME, 0.7f);
    our_set_position(3, &(Point){50, 1, 50}, NULL, NULL);
    our_set_attribute(3, ATTRIBUTE_VOLUME, 0.7f);
    check(g_loud[3] == 0.7f, "the radio of a car is unchanged");
    g_minute = 600; g_people.size = 0; stand(0, -200); hear(3);
    check(!g_has, "far away, nothing plays");
    stand(1, 1); hear(3);
    float close = g_loud[1];
    check(g_has && g_station_set == 2 && close > 0.45f && g_cut > 14000, "inside, close: full volume, clear");
    Source *s = &g_sources[0];
    uint8_t *object = thing_of(&g_objects, OBJECT_SIZE, s->object);
    check(!(*(uint32_t *)(object + FLAGS_AT) & IS_VISIBLE) && object[OBJECT_KIND_AT] == KIND_NOT_SAVED, "our object is invisible and not saved");
    stand(5.5f, 1); hear(3);
    float across = g_loud[1];
    check(across < close * 0.8f && across > 0.1f, "across the room: quieter");
    stand(0, -6); hear(3);
    float shut = g_loud[1], shut_cut = g_cut;
    check(shut > 0.005f && shut < 0.1f && shut_cut < 600, "outside, door shut: almost gone and muffled");
    g_matrices[1][door][0] = 0; g_matrices[1][door][1] = 1; hear(3);
    check(g_loud[1] > shut * 2.5f && g_cut > 2000, "outside, door open: louder and clearer");
    g_mission = 1; stand(1, 1); hear(3);
    check(fabsf(g_loud[1] - close * ON_A_MISSION) < 0.02f, "in a mission: quieter");
    g_mission = 0; g_slider = 0; hear(5);
    check(!g_has && !s->object, "radio volume 0 in the menu: silent, and the object is gone");
    g_slider = 64; hear(2); g_scene = 1; hear(5);
    check(!g_has, "silent in a cutscene");
    g_scene = 0; hear(2); g_driving = 1; hear(5);
    check(!g_has, "silent while CJ drives");
    g_driving = 0; stand(0, -1.2f); g_cj_heading = 180; g_helps = 0; s->explained = 0; hear(2);
    check(!g_helps, "CJ looks away: no text");
    g_cj_heading = 0; hear(2);
    check(g_helps == 1 && strstr(g_help, "switch off the radio"), "CJ looks at the radio: one text");
    g_yes = 1; tick(); g_yes = 0; hear(1);
    check(g_station_set == 3 && s->on, "yes: the next station");
    g_no = 1; tick(); g_no = 0; hear(5);
    check(!s->on && !g_has, "no: off");
    stand(0, -200); hear(5); stand(1, 1); hear(3);
    check(!g_has, "it stays off when he comes back");
    stand(0.7f, 0.7f);
    g_yes = 1; g_cj_heading = 135; tick(); g_yes = 0; hear(2);
    check(g_has && g_station_set == 3, "yes: on again");
    g_minute = 1199; hear(8);
    check(!g_has, "it stops in the evening");
    g_minute = 479; hear(4);
    check(g_has, "and starts in the morning");
    our_set_position(2, &(Point){0, 1, 0}, NULL, NULL); /* the next song */
    our_set_attribute(2, ATTRIBUTE_VOLUME, 0.9f);
    check(g_loud[2] < 0.55f, "the next song has our volume too");
    Source *phones = &g_sources[1];
    check(!phones->object, "nobody has worn the headphones until now");
    s->on = 1; g_minute = 600; stand(-4.2f, 2); g_cj_heading = 90; hear(3);
    our_set_position(3, &(Point){-5, 1, 2}, NULL, NULL);
    our_set_attribute(3, ATTRIBUTE_VOLUME, 0.9f);
    check(phones->object && fabsf(g_loud[3] - 0.6f) < 0.03f && s->gain < 0.05f, "headphones: CJ hears them, and the room is quiet");
    stand(-2.5f, 2); hear(1);
    our_set_attribute(3, ATTRIBUTE_VOLUME, 0.9f);
    check(g_loud[3] < 0.08f && s->gain > 0.2f, "one step back: only the room");
    hear(5);
    check(!phones->object, "and their station stops");
    g_has = 1; hear(1); stand(1, 1); hear(2);
    unmake(&g_objects, s->object); g_has = 0; tick();
    check(s->object == 0 || thing_of(&g_objects, OBJECT_SIZE, s->object), "the game removed our object: we make a new one");
    g_minute = 1300; hear(6);
    g_people.size = SLOTS;
    unmake(&g_objects, door << 8);
}

static void test_films(void) {
    printf("films\n");
    check(film_count() == 1, "one film, and one without a still is refused");
    int least = 255, most = 0;
    g_camera = (Point){0, 100, 1}; g_now = 60000; update_films();
    check(!g_changes, "nobody is near: nothing happens");
    g_camera = (Point){0, 10, 1};
    for (int i = 0; i < 20 * 10 - 1; i++) {
        g_now += 50;
        update_films();
        if (g_bright < least) least = g_bright;
        if (g_bright > most) most = g_bright;
    }
    check(g_changes == 4, "a film of 5 s with two stills changes four times in 10 s");
    check(least < 120 && most > 240, "the light flickers, and each still begins darker");
    g_loaded = 0; g_changes = 0; g_now += 2000; update_films();
    check(!g_changes, "the model is not loaded: we wait");
}

static void test_machines(void) {
    printf("machines\n");
    Source *saw = &g_sources[2];
    g_people.size = 0;
    g_scene = g_driving = g_mission = 0;
    g_minute = 600; stand(20, 0); g_now += 5000; hear(3); update_turns(0.05f);
    check(turn_count() == 1, "one thing that turns, and one without hours is refused");
    check(g_running && g_machine_loud > 0.1f && saw->on, "10 o'clock: the saw is loud");
    g_helps = 0; g_cj_heading = 90; stand(21, 0); g_no = 1; hear(1); g_no = 0;
    check(!g_helps && saw->on, "CJ cannot switch it");
    g_turned = 0; for (int i = 0; i < 20; i++) update_turns(0.05f);
    check(g_turned == 20, "and the blade turns in every frame");
    g_minute = 725; hear(5);
    for (int i = 0; i < 100; i++) update_turns(0.05f);
    g_turned = 0; update_turns(0.05f);
    check(!g_running && !g_turned, "at lunch both stand still");
    g_minute = 800; hear(2); update_turns(0.05f);
    check(g_running && g_turned, "after lunch both run again");
    g_blade_here = 0; g_turned = 0; update_turns(0.05f);
    check(!g_turned, "the blade is not loaded: nothing happens");
    g_blade_here = 1; g_minute = 1300; hear(5);
    check(!g_running, "silent at night");
    stand(0, -200); hear(5);
    g_people.size = SLOTS;
}

/* How many people of a home are not out at this hour. */
static int at_home_now(const Home *h) {
    int n = 0;
    for (int i = 0; i < h->person_count; i++) n += hours_now(&h->people[i])->count > 0;
    return n;
}

static void test_people(int own_file) {
    printf("people\n");
    Home *h = &g_homes[0];
    Point c = h->centre;
    g_sees_all = 0;
    g_cj = (Point){c.x, c.y - 200, c.z}; g_camera = g_cj; g_minute = 1140; run(3);
    check(!living(), "nobody exists when CJ is far away");
    g_cj.y = g_camera.y = c.y - 40; run(2);
    check(living() == at_home_now(h), "everybody is at home before CJ is close");
    int inside = g_created;
    g_quiet = 1; run(1440);
    g_cj = c; g_camera = c; run(1440); /* the second day, CJ stands in the house */
    g_quiet = 0;
    printf("        two days: %d came home, %d went out\n", g_created - inside, g_released);
    check(g_seen_change == 0, "nobody appeared or vanished before the camera");
    check(g_off_line == 0, "everybody walks along the lines");
    check(g_same_motion == 0, "never two people with the same motion");
    if (!own_file) check(g_released >= 2 && g_created - inside >= 2, "the man goes to work and comes home every day");
    int seen_spots = 0;
    for (g_minute = 0; g_minute < 1440; g_minute += 29) { g_quiet = 1; run(1); seen_spots += living(); g_quiet = 0; }
    check(seen_spots > 0, "somebody is at home");
    g_cj.y = g_camera.y = c.y - 200; run(3);
    check(!living() && !h->active, "CJ leaves: the house is empty");
    g_minute = 1140; g_sees_all = 1; g_cj.y = g_camera.y = c.y - 30; run(5);
    check(!living(), "nobody appears while the camera sees every place");
    g_sees_all = 0; run(3);
    check(living() == at_home_now(h), "they appear when it does not");
    g_sees_all = 1; g_cj.y = g_camera.y = c.y - 90; run(3);
    check(living() == at_home_now(h), "nobody vanishes while the camera sees them");
    g_sees_all = 0; run(1);
    check(!living(), "they are gone when it does not");
    g_cj.y = g_camera.y = c.y - 30; run(3); g_cj.y = c.y - 3; g_camera.y = c.y - 30; g_shoots = 1; tick(); run(1); g_shoots = 0;
    check(g_fled == at_home_now(h) && !living(), "CJ shoots: everybody runs away");
    run(5);
    check(!living(), "and stays away during this visit");
    g_cj.y = g_camera.y = c.y - 200; run(3); g_cj.y = g_camera.y = c.y - 40; run(3);
    check(living() == at_home_now(h), "on the next visit they are back");
    g_scene = 1; run(1);
    check(!living(), "nobody is there in a cutscene");
}

/* The game counts how often it has used a place in its lists, up to 127 and then from 0 again. The first place then gives the handle 0,
 * which we use for "nobody". */
static void test_handle_0(void) {
    printf("handle 0\n");
    const Point at = {900, 900, 1};
    int people_before = living(), objects_before = 0, objects_now = 0;
    uint8_t person_flag = g_body_flags[0], object_flag = g_thing_flags[0];
    g_body_flags[0] = 0xFF;
    int handle = create_person(7, 4, &at);
    if (!handle) handle = create_person(7, 4, &at);
    check(handle && living() == people_before + 1, "a person: we have him, and nobody is left behind");
    if (handle) command(DELETE_CHAR, "i", handle);
    g_body_flags[0] = person_flag;

    Source s = {.sound_at = at};
    for (int i = 0; i < SLOTS; i++) objects_before += !(g_thing_flags[i] & 0x80);
    g_thing_flags[0] = 0xFF;
    start(&s);
    if (!s.object) start(&s);
    for (int i = 0; i < SLOTS; i++) objects_now += !(g_thing_flags[i] & 0x80);
    check(s.object && objects_now == objects_before + 1, "the object of a radio: the same");
    if (s.object) command(DELETE_OBJECT, "i", s.object);
    g_thing_flags[0] = object_flag;
}

/* People of a home whose last point is outdoors. */
static int outdoors_now(const Home *h) {
    int n = 0;
    for (int i = 0; i < h->person_count; i++) n += h->people[i].state != ABSENT && h->outdoors[h->people[i].point];
    return n;
}

/* Whether the plans of the day ever bring somebody outdoors. */
static int goes_outdoors(const Home *h) {
    for (int i = 0; i < h->person_count; i++)
        for (int k = 0; k < h->people[i].day_count; k++) {
            const Hours *hours = &h->people[i].day[k];
            if (!hours->count) return 1;
            for (int s = 0; s < hours->count; s++)
                if (h->outdoors[h->spots[hours->spots[s]].point]) return 1;
        }
    return 0;
}

/* One tick after the other, until somebody is outdoors. The camera is where CJ is. */
static int wait_for_outdoors(const Home *h) {
    for (int i = 0; i < 1440 * 20 && !outdoors_now(h); i++) tick();
    return outdoors_now(h);
}

static void test_mission_near(Home *h) {
    printf("a mission near %s\n", h->name);
    const Point far_off = {h->centre.x, h->centre.y - 200, h->centre.z};
    g_quiet = 1;
    g_scene = g_shoots = g_sees_all = 0;
    g_cj = g_camera = far_off; run(3);
    g_minute = 300; g_cj = g_camera = h->centre; g_seen_change = 0; run(3);
    int before = g_created + g_released;
    run(1440);
    check(g_created + g_released > before, "without it, people come and go");
    g_seen_change = 0;
    if (goes_outdoors(h)) check(wait_for_outdoors(h) > 0, "somebody is outdoors");
    else printf("skipped: nobody here has a plan that brings him outdoors\n");
    g_sees_all = 1; g_near_mission = 1;
    int here = living();
    tick(); run(1);
    check(living() == here && !g_seen_change, "the mission starts, and nobody vanishes in view");
    g_sees_all = 0; g_camera = far_off; run(1);
    check(!outdoors_now(h), "nobody is outdoors as soon as the camera does not see it");
    g_camera = h->centre;
    int released = g_released, outdoors = 0;
    for (int i = 0; i < 1440 * 20 * 2; i++) { tick(); outdoors += outdoors_now(h) > 0; }
    check(!outdoors && g_released == released, "for two days, nobody goes out or comes from there");
    check(!g_seen_change && !g_off_line, "nobody appears in view or leaves the ways");
    g_cj = g_camera = far_off; run(3); g_minute = 1140; g_cj.y = g_camera.y = h->centre.y - 40; run(4);
    printf("        %d of %d people are in the room at 19 o'clock\n", living(), at_home_now(h));
    h->empty_in_mission = 1; g_camera = far_off; run(1);
    int left = 0; /* only here: other homes can be near */
    for (int i = 0; i < h->person_count; i++) left += h->people[i].state != ABSENT;
    check(!left, "with EmptyInMission, the room is empty");
    h->empty_in_mission = 0;
    g_near_mission = 0; g_cj = g_camera = h->centre; before = g_created + g_released; run(1440);
    check(g_created + g_released > before, "after the mission, people come and go again");
    g_cj = g_camera = far_off; run(3);
    check(!living(), "CJ leaves, and nobody of any home is left");
    g_quiet = 0;
}

/* A room of 10 x 6 m with one window in its south wall, which is 0.3 m thick. Every wall and every window is solid for the game. */
static void test_windows(void) {
    printf("windows\n");
    static PlaceRoom room = {.middle = {500, 500, 1}, .cosine = 1, .half_width = 5, .half_depth = 3, .low = -1, .high = 3, .opening_count = 1,
                             .openings = {{500, 497, 0, -1, 1, 0.3f}}};
    const Point inside = {500, 499, 1}, corner = {504.5f, 499, 1}, street = {500, 480, 1}, back = {500, 520, 1};
    const PlaceRoom *others = g_rooms;
    g_window_test = 1;
    g_camera = street;
    check(!visible(&inside), "without the windows of the room, the game says that nobody is visible");
    add_place_room(&room);
    check(visible(&inside), "from the street through the window");
    check(!visible(&corner), "not beside the window");
    g_camera = back;
    check(!visible(&inside), "not from behind the house");
    g_camera = inside;
    check(visible(&street), "from the room through the window to the street");
    check(!visible(&back), "not through the wall");
    g_window_test = 0;
    g_rooms = others;
}

static void test_errands(void) {
    printf("errands\n");
    static PlaceRoom room = {.middle = {500, 500, 1}, .cosine = 1, .half_width = 7, .half_depth = 7, .low = 0, .high = 3};
    const PlaceRoom *others = g_rooms;
    const Point at = {500, 499, 1}, old_cj = g_cj;
    add_place_room(&room);
    g_cj = (Point){497, 497, 1};
    int handle = create_person(7, 4, &(Point){at.x, at.y, at.z});
    if (!handle) handle = create_person(7, 4, &at);
    Point *me = position_of(body_of(handle));
    int cj = make(&g_people, PERSON_SIZE, 0, 0, g_cj); /* CJ is in the list of people */
    int trips = 0, at_table = 0, wrong = 0, lost = 0, open_floor = 0;
    for (int n = 0; n < 4000; n++) {
        Errand e = {0};
        tick(); /* only one search in a frame */
        *me = at;
        if (!start_errand(&e, handle, 90)) continue;
        trips++;
        at_table += e.motion && strstr(e.motion, "105") != NULL;
        open_floor += e.motion && (!strcmp(e.motion, "liftup") || !strcmp(e.motion, "putdwn"));
        int seconds = 0;
        for (; seconds < 60 * 20 && update_errand(&e, handle); seconds++) {
            tick();
            wrong += in_solid(me->x, me->y, 0.2f) || hypotf(me->x - g_cj.x, me->y - g_cj.y) < 0.6f;
        }
        lost += hypotf(me->x - at.x, me->y - at.y) > 0.3f || seconds == 60 * 20;
        if (trips == 200) break;
    }
    printf("        %d errands, %d at the table, %d on the open floor\n", trips, at_table, open_floor);
    check(trips >= 100 && at_table && open_floor, "somebody who stands finds things to do, also at a table");
    check(!wrong, "he never walks into the table, a wall, the stair or CJ");
    check(!lost, "and is always back at his place");
    g_cj = (Point){500, 400, 1};
    Errand e = {0};
    int far_off = 0;
    for (int n = 0; n < 300; n++) { tick(); *me = at; far_off += start_errand(&e, handle, 0); }
    check(!far_off, "nobody does this while CJ is far away");
    command(DELETE_CHAR, "i", handle);
    unmake(&g_people, cj);
    g_cj = old_cj;
    g_rooms = others;
    g_seen_change = 0;
}

int main(int argc, char **argv) {
    char path[MAX_PATH];
    memset(g_body_flags, 0x80, sizeof g_body_flags);
    memset(g_thing_flags, 0x80, sizeof g_thing_flags);
    setvbuf(stdout, NULL, _IONBF, 0);
    GetTempPathA(sizeof path - 30, path);
    strcat(path, "room_life_test.ini");
    FILE *f = fopen(path, "w");
    fputs(HOUSE, f);
    fclose(f);
    srand(7);
    read_music(path);
    read_life(argc > 2 ? argv[2] : path);
    read_films(argc > 2 ? argv[2] : path);
    read_turns(argc > 2 ? argv[2] : path);
    if (argc <= 2) check(home_count() == 1, "one home, and a line between points that do not exist is refused");
    test_music(argc > 1 ? argv[1] : NULL);
    if (argc <= 2) test_films();
    if (argc <= 2 && argc > 1) test_machines();
    if (argc <= 2) test_windows();
    if (argc <= 2) test_handle_0();
    if (argc <= 2) test_errands();
    if (home_count()) test_people(argc > 2);
    for (int i = 0; i < home_count(); i++)
        if (g_homes[i].mission_count) test_mission_near(&g_homes[i]);
    if (argc > 2) {
        read_music(argv[2]);
        printf("        the settings file has %d things with music\n", music_count());
    }
    DeleteFileA(path);
    printf("%d failed\n", failed);
    return failed != 0;
}
