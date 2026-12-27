/* AppRecipes.WalkInRooms.asi: what the walk-in rooms need besides models, in GTA San Andreas 1.0 US.
 *
 * The settings are in the INI file next to this add-on, which build.py writes. We number the lines Icon, Camera and Door and the sections
 * Room from 1. A room has one Space line, and then any number of Opening and Thing lines.
 *
 * [Icons]    Icon1=7, -2140.5, -2350.0, 30.6
 *     An icon on the map for a shop that Rockstar Games did not make. The first number is the icon of the game (7 is the barber). As with
 *     the other shops, the radar shows it only when it is near. The game writes its icons to the save file. We hide ours during that, so
 *     a save stays the same as without this add-on.
 *
 * [Dates]    Door1=DINER2, -2103.958, -2342.111, 29.617
 *     On a date, eating out counts only when CJ and his girlfriend go through the teleport of the original restaurant. A walk-in room has
 *     no teleport: Open San Andreas moves it 100 m under the ground. We bring it back for the time of a date.
 *
 * [Saves]    Save1=215.894, -112.278, 4.803
 *     The place of a save icon in one of our houses. The game removes every save icon while a woman whom CJ can date waits for him within
 *     65 m. The original icons are in other interiors, so nobody notices. Our houses are outdoors, and one of them is that close. While CJ
 *     is near an icon of this list, the save script does not look at her. During missions there are still no icons.
 *
 * [Missions] Mission1=GENOTB, 1288.800, 271.000, 18.555, CAT4, 7
 *            Door1=12310, 1288.008, 270.672, 18.547, 1
 *     A mission of the game stays in the original room, for example the robbery of a betting shop. From the first frame of the script
 *     with that name (CAT4) until it has ended for any reason, the teleport is back, the doors of our room (number 7) are locked, and we do
 *     not draw the people in it. The mission itself switches the teleport on and off, and we do not touch that. If CJ is in our room when
 *     the mission starts, we wait until he is outside. If it ends while he is in the original room, we wait until he is outdoors. A Door
 *     line has the model and the place of a street door, and the number of the mission.
 *
 * [Room1]    Space=-2075.2, -2316.7, 53.0, 8.1, 9.2, 29.0, 34.0
 *            Opening=-2070.8, -2316.9, 0.80, -0.60, 0.7
 *            Thing=12100, -2100.1, -2468.2, 29.7, 2
 *     Space is the middle of the room, its direction in degrees, half its sizes, and its lowest and highest z. An opening is a window or a
 *     door to the street: its middle, the direction to the outside, and half its width. A thing is a placed model: its number, its place
 *     and its group (enum Group). We do not draw things that nobody can see through an opening. A room without openings is drawn from
 *     every side.
 *
 * [Room9]    Space=249.4, -176.8, 0.0, 6.4, 12.3, -5.6, -0.1
 *            View=250.0, -165.4, 0.0, 7.0, 3.0, -0.1, 4.0
 *            Thing=12545, 243.0, -178.0, 0.5, 3
 *     A part of a place that nobody sees from outside, for example a cellar or a room upstairs without windows. It has View lines: boxes,
 *     written as a Space, from which the camera can look into the part, for example the room around the opening of a stair. We draw its
 *     things only while the camera is in the Space or in one of these boxes, or sees one of its Openings if it has any. A thing is in the
 *     part or in the main room, never in both. Parts come after all the places, so that the numbers of the places stay.
 *
 * [Plants]   Models=815, 647
 *     The game grows bushes and flowers by itself on grass, also on the ground under a building. In a room they come through the floor.
 *     We hide those models inside every Space.
 *
 *     The game also draws tufts of grass on ground that has a grass surface, and calculates the place of each tuft in every frame. We move
 *     the tufts inside every Space out of the view. This needs no settings.
 *
 * Seats
 *     Some chairs and counters of the game have a point for a person (a ped attractor), and the game puts a random person there. We choose
 *     the people of our rooms ourselves, so we let the game put nobody inside a Space. This needs no settings.
 *
 * [Cameras]  Camera1=-2106.0, -2465.7, 30.8, 1
 *     Some missions film from a point inside a building. The game does not draw walls from behind, so the camera looks out through them.
 *     A room in that building would be in the way. While the camera is at that point, we do not draw the room with the last number.
 *
 * Lamps
 *     The glow of a lamp is a picture that the game draws up to 0.8 m closer to the camera than the lamp, and Project2DFX makes every glow
 *     visible from 3000 m. For lamps with the flag "check obstacles", the game draws it over everything and only looks for buildings
 *     between the lamp and the camera, so it shines through closed doors. For the lamps among our things we use the depth of the picture
 *     instead: the graphics card then hides what is behind a wall, a door or a person. This needs no settings and no search for obstacles. */

#define VERSION "1.6.4"

#include <windows.h>
#include "../plugin-log/plugin_log.h"
#include <stddef.h>
#include <stdint.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define GAME_PROCESS_CALL 0x53E981u /* in Idle: call CGame::Process */
#define SAVE_CALL 0x5D1520u         /* in CGenericGameStorage::DoWorkSave: call CRadar::Save */
#define GRASS_CALL 0x5DAF38u        /* in the drawing of grass: calculate the place of one tuft */
#define SEAT_CALL 0x615C0Du         /* in CPopulation::GeneratePedsAtAttractors: call CPopulation::AddPedAtAttractor */
#define GLOW_CALL 0x6FD02Eu         /* in CEntity::ProcessLightsForEntity: call CCoronas::RegisterCorona */
#define TYPE_COORD 4
#define COLOUR_THREAT 5
#define SHOW_BLIP_ONLY 2
#define ICONS 175
#define IN_USE 2
/* build.py reads the limits with MOST_ from this file, and stops when the rooms need more. */
#define MOST_ICONS 64
#define MOST_CAMERAS 256
#define MOST_DOORS 1024
#define MOST_MISSIONS 128
#define MOST_MISSION_DOORS 512
#define MOST_ROOMS 4096
#define MOST_OPENINGS 32768
#define MOST_VIEWS 8192
#define MOST_THINGS 65536
#define MOST_HIDDEN 256 /* dummies and objects that we hide for the camera of a mission, or people in a closed room */
#define MODELS 32768
#define SCAN_FRAMES 30 /* we look at every building of the game once in this number of frames */
#define FAR_FRAMES 32  /* we look at a room that is far away once in this number of frames */
#define DOOR_FRAMES 30 /* during a date, we look at the teleports once in this number of frames */
#define CELL 8.0f      /* metres. The list of things is sorted by model and by square cells of the map. */
#define CELL_LISTS 65536u
#define USES_COLLISION 1u
#define DATE_FLAGS 1560u /* in the script space: the global variable 390, whose bit 1 says that a date is in progress */
#define DATE_IN_PROGRESS 2u
#define CAMERA_NEAR 0.5f /* metres, as all distances here */
#define SAME_PLACE 0.02f
#define SMALL_METRES 45.0f  /* small things are drawn up to this distance from an opening */
#define INSIDE_METRES 80.0f /* the other things inside a room, too */
#define SLACK 5.0f          /* what is visible stays so for this much longer, so that nothing flickers at the limit */
#define EARLY 4.0f          /* kit/visible.py has the same number, and AROUND */
#define AROUND 2.0f
#define AROUND_PART 0.3f /* the box of a part ends at a floor or a wall that nobody can see through */
#define VIEWS_AWAY 60.0f /* we look at the boxes of a part only when its middle is closer than this */
#define GLOW_PULL 0.2f      /* how much closer to the camera we draw a glow: more than a bulb, and less than a lamp hangs below a ceiling */
#define GRASS_UNDER 1.5f   /* metres of ground under a room without grass */
#define GRASS_AWAY 10000.0f /* the game draws grass only up to a few hundred metres */
#define PLANTS_AWAY 400.0f /* no plants grow this far from the camera. Rooms that are farther away are far. */
#define USUAL_VIEW 70.0f   /* degrees. A smaller angle is a zoom. */
#define BUILDING_SIZE 0x38u
#define DUMMY_SIZE 0x38u
#define OBJECT_SIZE 0x19Cu
#define PED_SIZE 0x7C4u
#define DOOR_LOCKED 0xCu /* in the flags at +0x40 of an object: CObject::LockDoor sets them */
#define PEOPLE_AWAY 150.0f /* people in a closed room are hidden when the camera is closer than this */
#define DOORSTEP 5.0f
#define STILL 100u         /* milliseconds */
#define SHOP_AREA 5004u    /* in the script space: the area that INTMAN remembers while a shop runs */
#define STOP_SHOP 4996u    /* in the script space: 1 tells the staff of a shop to go */
#define GOING_FRAMES 5     /* how long we tell them. Their scripts look in every frame. */
#define IS_VISIBLE 0x80u /* in the flags of an entity, at +0x1C */

typedef void(__cdecl *Function)(void);
typedef uint8_t(__cdecl *Save)(void);
typedef struct { /* CRadar::tRadarTrace */
    uint32_t colour, entity;
    float x, y, z;
    uint16_t counter, pad;
    float sphere;
    uint16_t size, pad2;
    void *entry;
    uint8_t sprite, flags, more, pad3;
} Trace;
_Static_assert(sizeof(Trace) == 0x28, "the size of an icon in the game");

#ifndef ICON_TEST
#define CAMERA_POSITION ((const float *)0xB6F9CCu)
#define VIEW_ANGLE (*(const float *)0x8D5038u)
#define DOORS (*(DoorPool **)0x96A7D8u)
#define SCRIPT_SPACE (*(uint8_t **)0x468D5Eu) /* read from the code, because Open Limit Adjuster moves it */
#define BUILDINGS (*(Pool **)0xB74498u)
#define DUMMIES (*(Pool **)0xB744A0u)
#define OBJECTS (*(Pool **)0xB7449Cu)
#define PEDS (*(Pool **)0xB74490u)
#define PLAYER (*(uint8_t **)0xB7CD98u)
#define AREA (*(const int *)0xB72914u)          /* CGame::currArea, 0 outdoors */
#define GAME_TIME (*(const uint32_t *)0xB7CB84u)
#define SCRIPTS (*(Script **)0xA8B42Cu)         /* CTheScripts::pActiveScripts */
#define LOCK_DOOR(object) ((void(__thiscall *)(void *))0x59F5C0u)(object) /* CObject::LockDoor closes a door and locks it */
#define TRACES ((Trace *)0xBA86F0u)
#define ADD_ICON ((int(__cdecl *)(int, float, float, float, int, int, const char *))0x583920u) /* CRadar::SetShortRangeCoordBlip */
#define SET_SPRITE ((void(__cdecl *)(int, int))0x583D70u)                                     /* CRadar::SetBlipSprite */
#endif

typedef struct { uint8_t *things; const uint8_t *flags; int32_t size; } Pool;
typedef struct { /* CEntryExit */
    char name[8];
    float left, top, right, bottom, z, angle;
    uint8_t rest[0x1C];
} Door;
_Static_assert(sizeof(Door) == 0x3C, "the size of an entrance in the game");
typedef struct { Door *things; const uint8_t *flags; int32_t size; } DoorPool;
typedef struct { char name[8]; float x, y, z; } Teleport;
typedef struct Script { /* CRunningScript */
    struct Script *next, *previous;
    char name[8];
    uint8_t rest[0x2C];
    int32_t locals[36];
    uint32_t wake_time;
    uint8_t more[0xC];
    uint8_t is_mission;
} Script;
_Static_assert(offsetof(Script, locals) == 0x3C && offsetof(Script, wake_time) == 0xCC && offsetof(Script, is_mission) == 0xDC, "a script in the game");
typedef struct { Teleport teleport; char script[8]; int room; uint8_t closed, inside, going; } Mission; /* closed: our room is, because the mission runs. going: see keep_shop_shut */
typedef struct { int model, mission; float x, y, z; uint8_t *locked; } MissionDoor;                 /* locked: the object that we locked */
enum Group { ALWAYS, SMALL, INSIDE, SHELL }; /* kit/visible.py explains them */
enum View { UNKNOWN, ALL, NO_SMALL, SHELL_ONLY, NOTHING, FILMED }; /* what we draw of a room */
typedef struct { float x, y, out_x, out_y, half; } Opening;
typedef struct { float x, y, z; int model, room, next, slot; uint8_t group, hidden; } Thing; /* slot: in the pool of buildings, or -1 */
typedef struct { float x, y, cosine, sine, wide, deep, low, high; } Box;
typedef struct { Box box; float away; int first_opening, openings, first_view, views, first_thing, things; enum View view; } Room;
typedef struct { float x, y, z; int room; } Camera;
typedef struct { Pool *pool; uint32_t size; int slot; uint8_t flag; } Hidden;
typedef struct { Hidden things[MOST_HIDDEN]; int count; } HiddenList;
typedef struct { int sprite, place; float x, y, z; } Icon;
typedef struct { /* the arguments of CCoronas::RegisterCorona */
    uint32_t id;
    void *attached_to;
    uint32_t red, green, blue, alpha;
    const float *place;
    float size, far_away;
    void *texture;
    uint32_t flare, reflection, check_obstacles, unused;
    float angle;
    uint32_t only_from_far;
    float pull;
} Glow;
_Static_assert(offsetof(Glow, pull) == 0x40, "the arguments of a glow in the game");
static Icon g_icons[MOST_ICONS];
static Camera g_cameras[MOST_CAMERAS];
static Teleport g_doors[MOST_DOORS];
static Mission g_missions[MOST_MISSIONS + 1]; /* from 1, as in the settings */
static MissionDoor g_mission_doors[MOST_MISSION_DOORS];
static Room g_rooms[MOST_ROOMS + 1]; /* from 1, as in the settings */
static Opening g_openings[MOST_OPENINGS];
static Box g_views[MOST_VIEWS];
static Thing g_things[MOST_THINGS];
static HiddenList g_filmed, g_people;
static int g_count, g_camera_count, g_door_count, g_room_count, g_opening_count, g_view_count, g_thing_count, g_plant_count, g_mission_count, g_mission_door_count;
static uint8_t g_plant[MODELS];
static int g_first_thing[CELL_LISTS]; /* the first thing of each list (list_of), plus 1. Thing.next is the next one, plus 1. */
static uint8_t g_is_used[MODELS];     /* whether a thing has this model */
static int g_near[MOST_ROOMS], g_near_count; /* the rooms that are not far from the camera, from draw_rooms */
static char g_log[MAX_PATH];
static Save g_save;

/* In the script PSAVE1: "$390 does not have bit 20", which is set while a woman waits for CJ. The script then also asks for bit 1. */
#define SAVE_TEST 0x15602
#define WAITING_BIT 20
#define OTHER_BIT 1
#define NEAR_SAVE 30.0f /* metres. She is farther away than that from every icon of ours. */
#define MOST_SAVES 32
static float g_saves[MOST_SAVES][3];
static int g_save_count;

static void log_line(const char *format, ...) {
    va_list args;
    va_start(args, format);
    plugin_log_v(g_log, format, args);
    va_end(args);
}

static int near_to(float a, float b, float distance) { return a - b < distance && b - a < distance; }

static int is_room_for(int count, int most, const char *what) {
    static const char *told;
    if (count == most && told != what) log_line("There are more than %d %s. We ignore the others.", most, told = what);
    return count < most;
}

static int read_icon(const char *line) {
    Icon icon = {.place = -1};
    if (sscanf(line, "%d , %f , %f , %f", &icon.sprite, &icon.x, &icon.y, &icon.z) != 4 || icon.sprite <= 0 || icon.sprite >= 64) return 0;
    if (is_room_for(g_count, MOST_ICONS, "icons")) g_icons[g_count++] = icon;
    return 1;
}

static int read_camera(const char *line) {
    Camera c;
    if (sscanf(line, "%f , %f , %f , %d", &c.x, &c.y, &c.z, &c.room) != 4 || c.room < 1 || c.room > MOST_ROOMS) return 0;
    if (is_room_for(g_camera_count, MOST_CAMERAS, "cameras")) g_cameras[g_camera_count++] = c;
    return 1;
}

static int read_door(const char *line) {
    Teleport d = {0};
    if (sscanf(line, "%7[^, ] , %f , %f , %f", d.name, &d.x, &d.y, &d.z) != 4) return 0;
    if (is_room_for(g_door_count, MOST_DOORS, "doors for dates")) g_doors[g_door_count++] = d;
    return 1;
}

static int read_save(const char *line) {
    float at[3];
    if (sscanf(line, "%f , %f , %f", &at[0], &at[1], &at[2]) != 3) return 0;
    if (is_room_for(g_save_count, MOST_SAVES, "save icons")) memcpy(g_saves[g_save_count++], at, sizeof at);
    return 1;
}

static int read_mission(const char *key, const char *line) {
    if (!strncmp(key, "Mission", 7)) {
        Mission m = {0};
        Teleport *t = &m.teleport;
        if (sscanf(line, "%7[^, ] , %f , %f , %f , %7[^, ] , %d", t->name, &t->x, &t->y, &t->z, m.script, &m.room) != 6 || m.room < 1 || m.room > MOST_ROOMS) return 0;
        if (is_room_for(g_mission_count, MOST_MISSIONS, "missions")) g_missions[++g_mission_count] = m;
        return 1;
    }
    MissionDoor d = {0};
    if (sscanf(line, "%d , %f , %f , %f , %d", &d.model, &d.x, &d.y, &d.z, &d.mission) != 5 || d.mission < 1 || d.mission > g_mission_count) return 0;
    if (is_room_for(g_mission_door_count, MOST_MISSION_DOORS, "doors for missions")) g_mission_doors[g_mission_door_count++] = d;
    return 1;
}

static int read_plants(char *line) {
    for (char *p = strtok(line, ", "); p; p = strtok(NULL, ", ")) {
        int model = atoi(p);
        if (model <= 0 || model >= MODELS) return 0;
        g_plant_count += !g_plant[model];
        g_plant[model] = 1;
    }
    return 1;
}

static int read_box(Box *b, const char *line) {
    float degrees;
    if (sscanf(line, "%f , %f , %f , %f , %f , %f , %f", &b->x, &b->y, &degrees, &b->wide, &b->deep, &b->low, &b->high) != 7) return 0;
    b->cosine = cosf(degrees * 0.0174532925f);
    b->sine = sinf(degrees * 0.0174532925f);
    return 1;
}

static int read_space(int number, const char *line) {
    Room r = {.first_opening = g_opening_count, .first_view = g_view_count, .first_thing = g_thing_count};
    if (!read_box(&r.box, line)) return 0;
    g_rooms[number] = r;
    g_room_count = number;
    return 1;
}

static int read_view(Room *r, const char *line) {
    Box b;
    if (!read_box(&b, line)) return 0;
    if (!is_room_for(g_view_count, MOST_VIEWS, "views")) return 1;
    g_views[g_view_count++] = b;
    r->views++;
    return 1;
}

static int read_opening(Room *r, const char *line) {
    Opening o;
    if (sscanf(line, "%f , %f , %f , %f , %f", &o.x, &o.y, &o.out_x, &o.out_y, &o.half) != 5) return 0;
    if (!is_room_for(g_opening_count, MOST_OPENINGS, "openings")) return 1;
    g_openings[g_opening_count++] = o;
    r->openings++;
    return 1;
}

/* floorf is slow on this processor type, because it is a function of the C library. */
static int cell_of(float at) {
    int cell = (int)(at / CELL);
    return cell - ((float)cell * CELL > at);
}

/* The list for the things of a model in one cell. Other models and cells can have the same list. */
static uint32_t list_of(int model, int column, int row) {
    uint32_t h = (uint32_t)model * 2654435761u ^ (uint32_t)column * 2246822519u ^ (uint32_t)row * 3266489917u;
    return (h ^ h >> 16) % CELL_LISTS;
}

static int read_thing(int number, const char *line) {
    Thing t = {.room = number, .slot = -1};
    int group;
    if (sscanf(line, "%d , %f , %f , %f , %d", &t.model, &t.x, &t.y, &t.z, &group) != 5) return 0;
    if (t.model <= 0 || t.model >= MODELS || group < ALWAYS || group > SHELL) return 0;
    if (!is_room_for(g_thing_count, MOST_THINGS, "things")) return 1;
    t.group = (uint8_t)group;
    uint32_t list = list_of(t.model, cell_of(t.x), cell_of(t.y));
    t.next = g_first_thing[list];
    g_things[g_thing_count++] = t;
    g_first_thing[list] = g_thing_count;
    g_is_used[t.model] = 1;
    g_rooms[number].things++;
    return 1;
}

static int read_room(int number, const char *key, const char *line) {
    if (number < 1) return 0;
    if (!is_room_for(number > MOST_ROOMS ? MOST_ROOMS : 0, MOST_ROOMS, "rooms")) return 1;
    if (!strcmp(key, "Space")) return number > g_room_count && read_space(number, line);
    if (number != g_room_count) return 0; /* the openings and things of a room come directly after its space */
    if (!strcmp(key, "Opening")) return read_opening(&g_rooms[number], line);
    if (!strcmp(key, "View")) return read_view(&g_rooms[number], line);
    return !strcmp(key, "Thing") && read_thing(number, line);
}

/* We read the file ourselves, because the functions of Windows open it again for every line. */
static void read_settings(const char *path) {
    static char line[8192];
    char section[32] = "";
    FILE *f = fopen(path, "r");
    if (!f) return;
    while (fgets(line, sizeof line, f)) {
        line[strcspn(line, "\r\n")] = 0;
        if (line[0] == '[') sscanf(line, "[%31[^]]", section);
        if (line[0] == '[' || line[0] == ';' || !line[0]) continue;
        char *value = strchr(line, '=');
        int good = 0;
        if (value) {
            *value++ = 0;
            if (!strcmp(section, "Icons")) good = read_icon(value);
            else if (!strcmp(section, "Cameras")) good = read_camera(value);
            else if (!strcmp(section, "Dates")) good = read_door(value);
            else if (!strcmp(section, "Saves")) good = read_save(value);
            else if (!strcmp(section, "Missions")) good = read_mission(line, value);
            else if (!strcmp(section, "Plants")) good = read_plants(value);
            else if (!strncmp(section, "Room", 4)) good = read_room(atoi(section + 4), line, value);
        }
        if (!good) log_line("We cannot read a line of [%s]: %s=%.80s", section, line, value ? value : "");
    }
    fclose(f);
}

static const float *place_of(const uint8_t *entity) {
    const float *matrix = *(const float *const *)(entity + 0x14);
    return matrix ? matrix + 12 : (const float *)(entity + 4);
}

static uint32_t *flags_of(uint8_t *entity) { return (uint32_t *)(entity + 0x1C); }
static int model_of(const uint8_t *entity) { return *(const uint16_t *)(entity + 0x22); }

static int is_thing(const Thing *t, const uint8_t *entity, float distance) {
    if (model_of(entity) != t->model) return 0;
    const float *at = place_of(entity);
    return near_to(at[0], t->x, distance) && near_to(at[1], t->y, distance) && near_to(at[2], t->z, distance);
}

/* The first of our things with the model and the place of an entity for which `accepts` is true, or NULL. accepts can be NULL. */
static Thing *find_thing(const uint8_t *entity, float distance, int (*accepts)(Thing *)) {
    int model = model_of(entity);
    if (model >= MODELS || !g_is_used[model]) return NULL;
    const float *at = place_of(entity);
    int last_column = cell_of(at[0] + distance), last_row = cell_of(at[1] + distance);
    for (int column = cell_of(at[0] - distance); column <= last_column; column++)
        for (int row = cell_of(at[1] - distance); row <= last_row; row++)
            for (int i = g_first_thing[list_of(model, column, row)]; i; i = g_things[i - 1].next)
                if (is_thing(&g_things[i - 1], entity, distance) && (!accepts || accepts(&g_things[i - 1]))) return &g_things[i - 1];
    return NULL;
}

/* The building of a thing, or NULL when we have not found it, or when the game has something else there now. */
static uint8_t *building_of(Thing *t) {
    const Pool *pool = BUILDINGS;
    if (t->slot < 0) return NULL;
    if (t->slot < pool->size && !(pool->flags[t->slot] & 0x80)) {
        uint8_t *entity = pool->things + (uint32_t)t->slot * BUILDING_SIZE;
        if (is_thing(t, entity, SAME_PLACE)) return entity;
    }
    t->slot = -1;
    t->hidden = 0;
    return NULL;
}

/* Whether a point is in a box. A margin below 0 makes the box smaller, but not lower. */
static int in_box(const Box *b, const float *at, float margin) {
    float up = margin > 0 ? margin : 0;
    float x = at[0] - b->x, y = at[1] - b->y;
    float along = x * b->cosine + y * b->sine, across = y * b->cosine - x * b->sine;
    return fabsf(along) < b->wide + margin && fabsf(across) < b->deep + margin && at[2] > b->low - up && at[2] < b->high + up;
}

static int in_room(const float *at) {
    for (int i = 0; i < g_near_count; i++)
        if (in_box(&g_rooms[g_near[i]].box, at, 0)) return 1;
    return 0;
}

/* How far the camera is from the closest opening through which someone could look into the room, or -1 when there is none. */
static float distance_to_view(const Room *r, const float *camera) {
    float best = -1;
    if (!r->openings) return r->away;
    for (int i = r->first_opening; i < r->first_opening + r->openings; i++) {
        const Opening *o = &g_openings[i];
        float x = camera[0] - o->x, y = camera[1] - o->y;
        if (x * o->out_x + y * o->out_y <= -EARLY) continue;
        float distance = sqrtf(x * x + y * y) - o->half;
        if (distance < 0) distance = 0;
        if (best < 0 || distance < best) best = distance;
    }
    return best;
}

static enum View view_of(const Room *r, const float *camera) {
    if (in_box(&r->box, camera, r->views ? AROUND_PART : AROUND)) return ALL;
    if (r->views) {
        for (int i = r->first_view; r->away < VIEWS_AWAY && i < r->first_view + r->views; i++)
            if (in_box(&g_views[i], camera, AROUND_PART)) return ALL;
        if (!r->openings) return NOTHING;
    }
    float distance = distance_to_view(r, camera), angle = VIEW_ANGLE;
    if (distance < 0) return NOTHING;
    if (angle > 1 && angle < USUAL_VIEW) distance *= angle / USUAL_VIEW; /* with a zoom, people see more from far away */
    if (distance > INSIDE_METRES + (r->view < SHELL_ONLY ? SLACK : 0)) return SHELL_ONLY;
    return distance > SMALL_METRES + (r->view < NO_SMALL ? SLACK : 0) ? NO_SMALL : ALL;
}

static int is_hidden(enum View view, int group) {
    if (view == FILMED) return 1;
    return (group == SMALL && view >= NO_SMALL) || (group == INSIDE && view >= SHELL_ONLY) || (group == SHELL && view == NOTHING);
}

/* We show only what we hid ourselves. The game and Open San Andreas hide things too, for their own reasons. */
static int apply(const Room *r) {
    int changed = 0;
    for (int i = r->first_thing; i < r->first_thing + r->things; i++) {
        Thing *t = &g_things[i];
        int hide = is_hidden(r->view, t->group);
        uint8_t *entity = hide == t->hidden ? NULL : building_of(t);
        if (!entity || (hide && !(*flags_of(entity) & IS_VISIBLE))) continue;
        if (hide) *flags_of(entity) &= ~IS_VISIBLE;
        else *flags_of(entity) |= IS_VISIBLE;
        t->hidden = (uint8_t)hide;
        changed++;
    }
    return changed;
}

static int hide(HiddenList *list, Pool *pool, uint32_t size, int slot) {
    uint32_t *flags = flags_of(pool->things + (uint32_t)slot * size);
    if (list->count == MOST_HIDDEN || !(*flags & IS_VISIBLE)) return 0;
    *flags &= ~IS_VISIBLE;
    for (int i = 0; i < list->count; i++) /* the game can show someone again whom we have hidden */
        if (list->things[i].pool == pool && list->things[i].slot == slot && list->things[i].flag == pool->flags[slot]) return 0;
    list->things[list->count++] = (Hidden){pool, size, slot, pool->flags[slot]};
    return 1;
}

static int show_hidden(HiddenList *list) {
    int changed = 0;
    for (int i = 0; i < list->count; i++) {
        const Hidden *h = &list->things[i];
        /* The flag byte of a slot changes when the game uses the slot for something else. */
        if (h->slot >= h->pool->size || h->pool->flags[h->slot] != h->flag) continue;
        *flags_of(h->pool->things + (uint32_t)h->slot * h->size) |= IS_VISIBLE;
        changed++;
    }
    list->count = 0;
    return changed;
}

/* A thing that people can push is a dummy while CJ is far away, and an object when he is near. The game hides the dummy of an object. If we
 * showed that dummy, there would be two doors in one place. So we remember what we hid. */
static int film_without(const Room *r, Pool *pool, uint32_t size) {
    int changed = 0;
    for (int i = 0; pool && i < pool->size; i++) {
        if (pool->flags[i] & 0x80) continue;
        for (int k = r->first_thing; k < r->first_thing + r->things; k++) {
            if (!is_thing(&g_things[k], pool->things + (uint32_t)i * size, 0.3f)) continue;
            changed += hide(&g_filmed, pool, size, i);
            break;
        }
    }
    return changed;
}

static int filmed_room(const float *at) {
    for (int i = 0; i < g_camera_count; i++) {
        const Camera *c = &g_cameras[i];
        if (near_to(at[0], c->x, CAMERA_NEAR) && near_to(at[1], c->y, CAMERA_NEAR) && near_to(at[2], c->z, CAMERA_NEAR)) return c->room;
    }
    return 0;
}

/* What we draw of a far room can only change slowly, so we look at a part of the far rooms in each frame. */
static void draw_rooms(void) {
    static int was_filmed, frame;
    const float *at = CAMERA_POSITION;
    if (!BUILDINGS) return;
    int filmed = filmed_room(at), changed = was_filmed && filmed != was_filmed ? show_hidden(&g_filmed) : 0;
    frame++;
    g_near_count = 0;
    for (int i = 1; i <= g_room_count; i++) {
        Room *r = &g_rooms[i];
        float x = at[0] - r->box.x, y = at[1] - r->box.y;
        r->away = sqrtf(x * x + y * y);
        if (r->away < PLANTS_AWAY) g_near[g_near_count++] = i;
        else if ((i + frame) % FAR_FRAMES && r->view != UNKNOWN && i != filmed && i != was_filmed) continue;
        enum View view = i == filmed ? FILMED : view_of(r, at);
        if (view == r->view) continue;
        r->view = view;
        int things = apply(r);
        if (i == filmed || i == was_filmed) changed += things;
    }
    if (filmed) { /* a dummy can become an object while the camera is there */
        changed += film_without(&g_rooms[filmed], DUMMIES, DUMMY_SIZE);
        changed += film_without(&g_rooms[filmed], OBJECTS, OBJECT_SIZE);
    }
    if (filmed && filmed != was_filmed) log_line("A mission films from inside room %d: %d things hidden.", filmed, changed);
    if (was_filmed && filmed != was_filmed) log_line("Room %d is visible again.", was_filmed);
    was_filmed = filmed;
}

static int is_our_thing(const uint8_t *entity) { return find_thing(entity, 0.3f, NULL) != NULL; }

/* Change how the game draws the glow of a lamp of our rooms. */
__attribute__((used)) static void __cdecl change_glow(const uint8_t *entity, Glow *glow) {
    if (!entity || !is_our_thing(entity)) return;
    glow->check_obstacles = 0; /* the game compares the depth only for glows without this flag */
    glow->reflection = 0;      /* the reflection on a wet street */
    if (glow->pull > GLOW_PULL) glow->pull = GLOW_PULL;
    if (glow->far_away > SMALL_METRES) glow->far_away = SMALL_METRES;
}

/* When the game unloads a map file and loads it again, the building can be back in the same slot, but visible. */
static int has_no_building(Thing *t) {
    uint8_t *entity = building_of(t);
    if (!entity) return 1;
    if (t->hidden && *flags_of(entity) & IS_VISIBLE) {
        t->hidden = 0;
        g_rooms[t->room].view = UNKNOWN;
    }
    return 0;
}

static void look_at_building(int slot, uint8_t *entity) {
    static int logged;
    int model = model_of(entity);
    if (model >= MODELS) return;
    if (g_plant[model] && *flags_of(entity) & (IS_VISIBLE | USES_COLLISION) && in_room(place_of(entity))) {
        *flags_of(entity) &= ~(IS_VISIBLE | USES_COLLISION);
        if (logged < 20 && ++logged) log_line("A plant grew in a room at %.1f %.1f, model %d: hidden.", place_of(entity)[0], place_of(entity)[1], model);
    }
    Thing *t = find_thing(entity, SAME_PLACE, has_no_building);
    if (!t) return;
    t->slot = slot;
    g_rooms[t->room].view = UNKNOWN; /* so that draw_rooms looks at the room again */
}

/* We look at a part of the buildings in each frame, for new plants and for the things of our rooms. */
static void scan_buildings(void) {
    static int next, rounds;
    const Pool *pool = BUILDINGS;
    if (!g_room_count || !pool) return;
    int last = next + pool->size / SCAN_FRAMES + 1;
    if (last > pool->size) last = pool->size;
    for (; next < last; next++)
        if (!(pool->flags[next] & 0x80)) look_at_building(next, pool->things + (uint32_t)next * BUILDING_SIZE);
    if (next < pool->size) return;
    next = 0;
    if (++rounds != 3) return;
    int found = 0;
    for (int i = 0; i < g_thing_count; i++) found += g_things[i].slot >= 0;
    log_line("Rooms: %d, openings: %d, things: %d, of which %d are buildings. Buildings in the game: %d.", g_room_count, g_opening_count, g_thing_count, found, pool->size);
}

/* Bring a teleport back, or put it away again. Return whether it moved. The game stores the height of an entrance 1 m higher than in its map
 * files. The place where someone comes out of the original room is stored elsewhere and stays. */
static int move_teleport(const Teleport *t, int back) {
    DoorPool *pool = DOORS;
    int moved = 0;
    for (int i = 0; pool && i < pool->size; i++) {
        Door *door = &pool->things[i];
        if (pool->flags[i] & 0x80 || strncmp(door->name, t->name, 8)) continue;
        if (!near_to((door->left + door->right) / 2, t->x, 1) || !near_to((door->top + door->bottom) / 2, t->y, 1)) continue;
        float z = t->z + 1 - (back ? 0 : 130);
        if (!near_to(door->z, z, back ? 0.5f : 40)) { door->z = z; moved++; }
    }
    return moved;
}

static void move_doors(void) {
    static int was, frame;
    const uint8_t *script = SCRIPT_SPACE;
    if (!g_door_count || !DOORS || !script) return;
    int date = (*(const uint32_t *)(script + DATE_FLAGS) & DATE_IN_PROGRESS) != 0 || (was && AREA), moved = 0;
    if (!date && !was) return;
    if (date == was && ++frame % DOOR_FRAMES) return; /* when a save is loaded, the teleports are at their first places again */
    for (int k = 0; k < g_door_count; k++) moved += move_teleport(&g_doors[k], date);
    if (moved) log_line(date ? "A date begins: %d doors of restaurants are back." : "The date is over: %d doors are gone again.", moved);
    was = date;
}

static Script *find_script(const char *name, int mission) {
    for (Script *s = SCRIPTS; s; s = s->next)
        if (!_strnicmp(s->name, name, 8) && (!mission || s->is_mission)) return s;
    return NULL;
}

static void lock_doors(int mission, int lock) {
    Pool *pool = OBJECTS;
    for (int k = 0; pool && k < g_mission_door_count; k++) {
        MissionDoor *d = &g_mission_doors[k];
        const Thing door = {.model = d->model, .x = d->x, .y = d->y, .z = d->z};
        if (d->mission != mission || (!lock && !d->locked)) continue;
        for (int i = 0; i < pool->size; i++) {
            uint8_t *object = pool->things + (uint32_t)i * OBJECT_SIZE;
            uint32_t *flags = (uint32_t *)(object + 0x40);
            if (pool->flags[i] & 0x80 || !is_thing(&door, object, 0.3f)) continue;
            if (lock && (*flags & DOOR_LOCKED) != DOOR_LOCKED) {
                LOCK_DOOR(object);
                d->locked = object;
            } else if (!lock && d->locked == object) *flags &= ~DOOR_LOCKED;
        }
        if (!lock) d->locked = NULL;
    }
}

/* The people of our shop and its customers are not there while the original room is in use. The script of the shop can still run, so we do
 * not remove them. */
static void hide_people(const Room *r) {
    Pool *pool = PEDS;
    for (int i = 0; pool && i < pool->size; i++) {
        uint8_t *ped = pool->things + (uint32_t)i * PED_SIZE;
        if (!(pool->flags[i] & 0x80) && ped != PLAYER && in_box(&r->box, place_of(ped), 0)) hide(&g_people, pool, PED_SIZE, i);
    }
}

static void start_or_end(Mission *m, int number, int close) {
    int moved = close || m->closed ? move_teleport(&m->teleport, close) : 0;
    if (close || m->closed) lock_doors(number, close);
    if (close != m->closed)
        log_line(close ? "%s runs: the teleport %s is back (%d), and room %d is closed." : "%s: the teleport %s is gone again (%d), and room %d is open.", m->script,
                 m->teleport.name, moved, m->room);
    if (!close && m->closed) show_hidden(&g_people);
    m->closed = (uint8_t)close;
}

/* INTMAN, the script of the game that starts the shops, has 1 in its first local variable while a shop runs, and then remembers its area. It
 * ends the shop when CJ is in another area. Near our closed room we need two things:
 * - No shop starts. On the doorstep, Open San Andreas already reports that CJ is in the shop, because its box for the shop is rough.
 *   INTMAN would put the staff into our room, and the original room, which has the same area, would have none.
 * - A shop that already runs in our room ends, for the same reason. We tell the staff to go, and then make INTMAN forget the area. */
static void keep_shop_shut(Mission *m, int on_doorstep) {
    uint8_t *space = SCRIPT_SPACE;
    Script *shops = on_doorstep || m->going ? find_script("INTMAN", 0) : NULL;
    if (!shops || !space) m->going = 0;
    else if (shops->locals[0] == 1 && m->going < GOING_FRAMES) {
        *(int32_t *)(space + STOP_SHOP) = 1;
        m->going++;
    } else if (shops->locals[0] == 1) *(int32_t *)(space + SHOP_AREA) = -1;
    else {
        m->going = 0;
        if (on_doorstep) shops->wake_time = GAME_TIME + STILL;
    }
}

static void close_rooms(void) {
    uint8_t *player = PLAYER;
    if (!player) return;
    const float *at = place_of(player);
    for (int i = 1; i <= g_mission_count; i++) {
        Mission *m = &g_missions[i];
        const Room *r = &g_rooms[m->room];
        /* When the mission ends in the original room, we wait until CJ has come out of it. */
        int runs = find_script(m->script, 1) != NULL || (m->closed && AREA);
        if (!runs && !m->closed) { m->inside = m->going = 0; continue; }
        /* He is inside when he is well behind the walls, and then until he is 1 m outside. So a door never closes on him, and it does not
         * open for someone on the doorstep. */
        m->inside = in_box(&r->box, at, m->inside ? 1 : -1);
        start_or_end(m, i, runs && !m->inside);
        if (!m->closed) continue;
        if (r->away < PEOPLE_AWAY) hide_people(r);
        keep_shop_shut(m, AREA == 0 && in_box(&r->box, at, DOORSTEP));
    }
}

/* Near one of our save icons, the script asks twice for OTHER_BIT instead of asking for WAITING_BIT. */
static void keep_save_icons(void) {
    static const uint8_t test[] = {0xB4, 0x88, 0x02, 0x18, 0x06, 0x04};
    uint8_t *code = (uint8_t *)SCRIPT_SPACE + SAVE_TEST, *bit = code + sizeof test;
    uint8_t *player = PLAYER;
    if (!player || !g_save_count || memcmp(code, test, sizeof test) || (*bit != WAITING_BIT && *bit != OTHER_BIT)) return;
    const float *at = place_of(player);
    int is_near = 0;
    for (int i = 0; i < g_save_count && !AREA; i++) {
        const float *s = g_saves[i];
        is_near |= near_to(at[0], s[0], NEAR_SAVE) && near_to(at[1], s[1], NEAR_SAVE) && near_to(at[2], s[2], NEAR_SAVE);
    }
    *bit = is_near ? OTHER_BIT : WAITING_BIT;
}

/* Loading a save or starting a new game removes every icon, and the place in the list can then be used for another one. */
static Trace *our_trace(const Icon *icon) {
    if (icon->place < 0) return NULL;
    Trace *t = &TRACES[icon->place];
    return t->flags & IN_USE && t->sprite == icon->sprite && t->x == icon->x && t->y == icon->y ? t : NULL;
}

static void show_icons(void) {
    for (int i = 0; i < g_count; i++) {
        Icon *icon = &g_icons[i];
        if (our_trace(icon)) continue;
        int handle = ADD_ICON(TYPE_COORD, icon->x, icon->y, icon->z, COLOUR_THREAT, SHOW_BLIP_ONLY, "CODE");
        icon->place = handle == -1 || (handle & 0xFFFF) >= ICONS ? -1 : handle & 0xFFFF;
        if (icon->place >= 0) SET_SPRITE(handle, icon->sprite);
    }
}

static uint8_t __cdecl save_hook(void) {
    for (int i = 0; i < g_count; i++) {
        Trace *t = our_trace(&g_icons[i]);
        if (t) t->flags &= ~IN_USE;
        else g_icons[i].place = -1;
    }
    uint8_t result = g_save();
    for (int i = 0; i < g_count; i++)
        if (g_icons[i].place >= 0) TRACES[g_icons[i].place].flags |= IN_USE;
    return result;
}

static void *replace_call(uint8_t *code, void *target) {
    DWORD protection;
    if (code[0] != 0xE8 || !VirtualProtect(code, 5, PAGE_EXECUTE_READWRITE, &protection)) return NULL;
    int32_t *offset = (int32_t *)(code + 1);
    void *old_target = code + 5 + *offset;
    *offset = (int32_t)((uint8_t *)target - (code + 5));
    VirtualProtect(code, 5, protection, &protection);
    FlushInstructionCache(GetCurrentProcess(), code, 5);
    return old_target;
}

/* The game has the entity in ebp here. Open San Andreas changes the same call and also reads ebp, so we keep every register. */
__attribute__((used)) static void *g_register_glow;
__attribute__((naked)) static void glow_hook(void) {
    __asm__("pushal\n"
            "pushfl\n"
            "leal 40(%esp), %eax\n"
            "pushl %eax\n"
            "pushl %ebp\n"
            "call _change_glow\n"
            "addl $8, %esp\n"
            "popfl\n"
            "popal\n"
            "jmp *_g_register_glow\n");
}

/* The arguments after the place are the triangle, two of its corners and two random numbers. */
typedef void *(__cdecl *PlaceGrass)(float *place, void *a, void *b, void *c, uint32_t d, uint32_t e);
static PlaceGrass g_place_grass;

/* The game does not draw a tuft that is too far from the camera, and still uses as many random numbers for it, so the other tufts stay
 * where they are. */
static void *__cdecl grass_hook(float *place, void *a, void *b, void *c, uint32_t d, uint32_t e) {
    void *result = g_place_grass(place, a, b, c, d, e);
    /* The ground can be a little under the lowest point of the room, and the grass on it still comes through the floor. */
    const float higher[3] = {place[0], place[1], place[2] + GRASS_UNDER};
    if (in_room(place) || in_room(higher)) place[2] -= GRASS_AWAY;
    return result;
}

typedef struct { float x, y, z; } Place;
typedef int(__cdecl *AddSeated)(int model, void *effect, Place place, void *entity, int decisions);
static AddSeated g_add_seated;

static int __cdecl seat_hook(int model, void *effect, Place place, void *entity, int decisions) {
    static int logged;
    if (!in_room(&place.x)) return g_add_seated(model, effect, place, entity, decisions);
    if (logged < 20 && ++logged) log_line("The game wanted to seat model %d in a room at %.1f %.1f %.1f: nobody comes.", model, place.x, place.y, place.z);
    return 0;
}

#ifndef ICON_TEST
static Function g_process;

static void process_hook(void) {
    g_process();
    show_icons();
    draw_rooms();
    move_doors();
    close_rooms();
    keep_save_icons();
    scan_buildings();
}

BOOL WINAPI DllMain(HINSTANCE self, DWORD reason, LPVOID reserved) {
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) {
        char ini[MAX_PATH];
        DisableThreadLibraryCalls(self);
        DWORD n = GetModuleFileNameA(self, g_log, MAX_PATH);
        char *dot = strrchr(g_log, '.');
        if (!n || n >= MAX_PATH || !dot) return TRUE;
        strcpy(dot, ".ini");
        strcpy(ini, g_log);
        strcpy(dot, ".log");
        read_settings(ini);
        if (!g_count && !g_door_count && !g_room_count) return TRUE;
        /* Without the change to saving, our icons would be in the save, so we add none. */
        g_save = (Save)replace_call((uint8_t *)SAVE_CALL, (void *)save_hook);
        if (g_save) g_process = (Function)replace_call((uint8_t *)GAME_PROCESS_CALL, (void *)process_hook);
        if (g_process && g_thing_count) g_register_glow = replace_call((uint8_t *)GLOW_CALL, (void *)glow_hook);
        if (g_process && g_thing_count && !g_register_glow) log_line("The lamps stay as they are, because the code of the game at %X is not what we expect.", GLOW_CALL);
        if (g_process) {
            g_place_grass = (PlaceGrass)replace_call((uint8_t *)GRASS_CALL, (void *)grass_hook);
            g_add_seated = (AddSeated)replace_call((uint8_t *)SEAT_CALL, (void *)seat_hook);
            if (!g_place_grass) log_line("Grass can grow through floors, because the code of the game at %X is not what we expect.", GRASS_CALL);
            if (!g_add_seated) log_line("The game can seat people in our rooms, because its code at %X is not what we expect.", SEAT_CALL);
        }
        log_line(VERSION " %s. Icons: %d, cameras of missions: %d, doors for dates: %d, save icons: %d, missions in original rooms: %d, rooms: %d, models of plants: %d.",
                 g_process ? "is on" : "is off, because this is not the game version that we expect", g_count, g_camera_count, g_door_count, g_save_count, g_mission_count, g_room_count, g_plant_count);
    }
    return TRUE;
}
#endif
