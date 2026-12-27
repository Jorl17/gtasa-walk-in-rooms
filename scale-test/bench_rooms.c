/* Measures what the add-on of the rooms costs in a frame, with the settings that synth.py made.
 *
 *     bench_rooms.exe <AppRecipes.WalkInRooms.ini>
 *
 * The list of buildings has every thing of the rooms, and as many others as the game has with its mods. Some of the others have the models
 * of our things or of wild plants. The camera moves once along the map. */
#include <stdint.h>
#include <stdio.h>
#define ICON_TEST
#define CAMERA_POSITION g_at
#define VIEW_ANGLE 70.0f
#define BUILDINGS ((Pool *)&g_buildings)
#define DUMMIES ((Pool *)&g_none)
#define OBJECTS ((Pool *)&g_none)
#define DOORS ((DoorPool *)&g_none)
#define PEDS ((Pool *)&g_none)
#define PLAYER ((uint8_t *)NULL)
#define AREA 0
#define GAME_TIME 5000u
#define SCRIPTS ((Script *)NULL)
#define LOCK_DOOR(object) ((void)(object))
#define SCRIPT_SPACE ((uint8_t *)NULL)
#define TRACES ((Trace *)g_list)
#define ADD_ICON(...) -1
#define SET_SPRITE(...) ((void)0)
typedef struct { void *things; uint8_t *flags; int size; } List;
static List g_buildings, g_none;
static float g_at[3];
static uint8_t g_list[175 * 0x28];
#include ROOM_ADDON

#define OTHERS 26000 /* buildings of the game and of other mods: 21,000 lines in the map files, and those that are loaded near CJ */
#define LAMPS 60     /* of the game, with a model that our rooms have too, in view */
#define FRAMES 3000

static double microseconds(void) {
    LARGE_INTEGER now, each;
    QueryPerformanceCounter(&now);
    QueryPerformanceFrequency(&each);
    return (double)now.QuadPart * 1e6 / (double)each.QuadPart;
}

static float anywhere(void) { return (float)(rand() * 32768 + rand()) / (32768.0f * 32768.0f) * 5800 - 2900; }

static void put(int slot, int model, float x, float y, float z) {
    uint8_t *e = (uint8_t *)g_buildings.things + (uint32_t)slot * BUILDING_SIZE;
    const float at[3] = {x, y, z};
    *(uint32_t *)(void *)(e + 0x1C) = IS_VISIBLE | USES_COLLISION;
    *(uint16_t *)(void *)(e + 0x22) = (uint16_t)model;
    memcpy(e + 4, at, sizeof at);
    g_buildings.flags[slot] = 1;
}

typedef struct { const char *name; double sum, most; } Cost;
static void measure(Cost *c, double start) {
    double passed = microseconds() - start;
    c->sum += passed;
    if (passed > c->most) c->most = passed;
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    snprintf(g_log, sizeof g_log, "%s.log", argv[1]);
    double start = microseconds();
    read_settings(argv[1]);
    printf("%d rooms, %d openings, %d things: read in %.0f ms\n", g_room_count, g_opening_count, g_thing_count, (microseconds() - start) / 1000);
    int size = OTHERS + g_thing_count;
    g_buildings = (List){calloc((size_t)size, BUILDING_SIZE), calloc((size_t)size, 1), size};
    static const int plants[] = {650, 747, 757, 759, 800, 801, 803, 804};
    for (int i = 0; i < OTHERS; i++) {
        int model = i % 20 == 0 ? plants[i / 20 % 8] : i % 20 == 1 && g_thing_count ? g_things[rand() % g_thing_count].model : 15000 + i % 3000;
        put(i, model, anywhere(), anywhere(), 10);
    }
    for (int i = 0; i < g_thing_count; i++) put(OTHERS + i, g_things[i].model, g_things[i].x, g_things[i].y, g_things[i].z);
    Cost rooms = {"draw_rooms", 0, 0}, scan = {"scan_buildings", 0, 0}, glow = {"lamps", 0, 0};
    for (int f = 0; f < FRAMES + 4 * SCAN_FRAMES; f++) {
        g_at[0] = -2900 + 5800.0f * (float)f / FRAMES;
        g_at[1] = -2300;
        g_at[2] = 30;
        int counts = f >= 4 * SCAN_FRAMES; /* the first rounds find our things */
        Cost ignored = {0};
        start = microseconds();
        draw_rooms();
        measure(counts ? &rooms : &ignored, start);
        start = microseconds();
        scan_buildings();
        measure(counts ? &scan : &ignored, start);
        start = microseconds();
        for (int i = 0; i < LAMPS; i++) {
            Glow g = {.pull = 1};
            change_glow((uint8_t *)g_buildings.things + (uint32_t)(20 * i + 1) * BUILDING_SIZE, &g);
        }
        measure(counts ? &glow : &ignored, start);
    }
    int found = 0;
    for (int i = 0; i < g_thing_count; i++) found += g_things[i].slot >= 0;
    printf("found %d of the things\n", found);
    const Cost *all[] = {&rooms, &scan, &glow};
    double together = 0;
    for (int i = 0; i < 3; i++) {
        printf("%-15s %7.1f us in a frame, at most %.0f us\n", all[i]->name, all[i]->sum / FRAMES, all[i]->most);
        together += all[i]->sum / FRAMES;
    }
    printf("together        %7.1f us\n", together);
    return 0;
}
