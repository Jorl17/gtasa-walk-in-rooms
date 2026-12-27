/* Tests the add-on with copies of the lists of the game.   test_room_addon.exe <settings file to write> */
#include <stdint.h>
#include <stdio.h>
static int fake_add(int type, float x, float y, float z, int colour, int display, const char *name);
static void fake_sprite(int handle, int sprite);
static void fake_lock(uint8_t *object);
#define ICON_TEST
#define CAMERA_POSITION g_at
#define VIEW_ANGLE g_angle
#define BUILDINGS (g_no_game ? NULL : (Pool *)&g_buildings)
#define DUMMIES ((Pool *)&g_dummies)
#define OBJECTS ((Pool *)&g_objects)
#define DOORS ((DoorPool *)&g_entrances)
#define PEDS ((Pool *)&g_peds)
#define PLAYER g_player
#define AREA g_area
#define GAME_TIME 5000u
#define SCRIPTS g_scripts
#define LOCK_DOOR fake_lock
#define SCRIPT_SPACE g_script
#define TRACES ((Trace *)g_list)
#define ADD_ICON fake_add
#define SET_SPRITE fake_sprite
typedef struct { void *things; uint8_t *flags; int size; } List;
static List g_buildings, g_dummies, g_objects, g_entrances, g_peds;
static uint8_t *g_player;
static int g_area, g_locks;
static struct Script *g_scripts;
static unsigned char g_script[90000];
static float g_at[3], g_angle = 70;
static int g_no_game;
static void *g_list;
#include "room_addon.c"

static Trace list[ICONS];
static int failed, added, seen_in_save;
static const char *g_settings;

static void check(int ok, const char *what) {
    printf("%s  %s\n", ok ? "ok    " : "FAILED", what);
    failed += !ok;
}

static int fake_add(int type, float x, float y, float z, int colour, int display, const char *name) {
    (void)type; (void)colour; (void)display; (void)name;
    added++;
    for (int i = 0; i < ICONS; i++) {
        if (list[i].flags & IN_USE) continue;
        list[i] = (Trace){.flags = IN_USE | 4, .x = x, .y = y, .z = z, .counter = (uint16_t)(list[i].counter + 1)};
        return list[i].counter << 16 | i;
    }
    return -1;
}

static void fake_sprite(int handle, int sprite) { list[handle & 0xFFFF].sprite = (uint8_t)sprite; }

/* As CObject::LockDoor: it closes the door and sets the flags. */
static void fake_lock(uint8_t *object) {
    *(uint32_t *)(object + 0x40) |= DOOR_LOCKED;
    g_locks++;
}

static int barbers_on_map(void) {
    int n = 0;
    for (int i = 0; i < ICONS; i++) n += list[i].flags & IN_USE && list[i].sprite == 7;
    return n;
}

static uint8_t __cdecl fake_save(void) {
    seen_in_save = barbers_on_map();
    return 1;
}

static void settings(const char *text) {
    g_count = g_camera_count = g_door_count = g_room_count = g_opening_count = g_view_count = g_thing_count = g_plant_count = g_mission_count = g_mission_door_count = g_save_count = 0;
    memset(g_first_thing, 0, sizeof g_first_thing);
    memset(g_plant, 0, sizeof g_plant);
    FILE *f = fopen(g_settings, "w");
    fputs(text, f);
    fclose(f);
    read_settings(g_settings);
}

static uint8_t *entity(List *pool, int slot, uint32_t size) { return (uint8_t *)pool->things + (uint32_t)slot * size; }

static void put(List *pool, int slot, uint32_t size, int model, float x, float y, float z) {
    uint8_t *e = entity(pool, slot, size);
    float at[3] = {x, y, z};
    memset(e, 0, size);
    *flags_of(e) = IS_VISIBLE | USES_COLLISION;
    *(int16_t *)(e + 0x22) = (int16_t)model;
    memcpy(e + 4, at, sizeof at);
    pool->flags[slot] = 1;
}

static int building_flags(int slot) { return (int)*flags_of(entity(&g_buildings, slot, BUILDING_SIZE)); }
static int is_drawn(List *pool, int slot, uint32_t size) { return (*flags_of(entity(pool, slot, size)) & IS_VISIBLE) != 0; }

static void frames(int n) {
    while (n--) {
        draw_rooms();
        scan_buildings();
    }
}

/* Which of the first four buildings are drawn with the camera at a point, for example "1101". */
static int drawn_from(float x, float y, float z, const char *expected) {
    int same = 1;
    g_at[0] = x; g_at[1] = y; g_at[2] = z;
    frames(3);
    for (int i = 0; i < 4; i++) same &= is_drawn(&g_buildings, i, BUILDING_SIZE) == (expected[i] == '1');
    return same;
}

static void test_icons(void) {
    settings("[Icons]\nIcon1=7, -2140.5, -2350.0, 30.6\nIcon2=nonsense\nIcon3=14,1,2,3\n");
    check(g_count == 2 && g_icons[0].x == -2140.5f && g_icons[1].sprite == 14, "reads the icons and skips a bad line");
    for (int i = 0; i < 5; i++) list[i] = (Trace){.flags = IN_USE, .sprite = 6};
    for (int i = 0; i < 100; i++) show_icons();
    check(barbers_on_map() == 1 && added == 2, "each icon is added once");
    check(save_hook() == 1 && seen_in_save == 0 && barbers_on_map() == 1, "a save does not have the icon, and it is still there afterwards");
    memset(list, 0, sizeof list);
    list[5] = (Trace){.flags = IN_USE, .sprite = 9, .x = 4};
    show_icons();
    show_icons();
    check(barbers_on_map() == 1 && list[5].sprite == 9 && added == 4, "after a load it comes back, and other icons stay");
    int same = 1;
    for (int i = 0; i < ICONS; i++) list[i] = (Trace){.flags = IN_USE, .sprite = 1};
    show_icons();
    save_hook();
    for (int i = 0; i < ICONS; i++) same &= list[i].flags == IN_USE && list[i].sprite == 1;
    check(same, "with a full list nothing changes");
}

static void test_dates(void) {
    static Door d[4];
    static uint8_t free_slots[4];
    g_entrances = (List){d, free_slots, 4};
    for (int i = 0; i < 4; i++) {
        float x = i == 2 ? 300 : -2104, y = -2342.1f;
        d[i] = (Door){.left = x - .75f, .right = x + .75f, .bottom = y - .75f, .top = y + .75f, .z = i ? 30.6f : -99};
        memcpy(d[i].name, i == 1 ? "DINER1" : "DINER2", 7);
    }
    settings("[Dates]\nDoor1=DINER2, -2103.958, -2342.111, 29.617\n");
    free_slots[3] = 0x80;
    move_doors();
    check(g_door_count == 1 && d[0].z == -99, "without a date the door stays away");
    g_script[DATE_FLAGS] = DATE_IN_PROGRESS;
    move_doors();
    move_doors();
    check(near_to(d[0].z, 30.617f, .001f) && d[1].z == 30.6f && d[2].z == 30.6f, "on a date the door of the restaurant is back");
    g_script[DATE_FLAGS] = 1;
    g_area = 1;
    move_doors();
    check(near_to(d[0].z, 30.617f, .001f), "when the date ends in the restaurant, the door waits until CJ has come out");
    g_area = 0;
    move_doors();
    check(d[0].z < -50 && d[1].z == 30.6f && d[2].z == 30.6f && d[3].z == 30.6f, "after the date it is gone, and other doors stay");
}

static void test_plants(void) {
    settings("[Plants]\nModels=647, 815\n[Room1]\nSpace=-2075.2, -2316.7, 53.0, 8.1, 9.2, 29.0, 34.0\n");
    put(&g_buildings, 0, BUILDING_SIZE, 815, -2072.86f, -2320.87f, 29.62f);
    put(&g_buildings, 1, BUILDING_SIZE, 815, -2060, -2320, 29.6f);
    put(&g_buildings, 2, BUILDING_SIZE, 2241, -2072.86f, -2320.87f, 29.62f);
    put(&g_buildings, 3, BUILDING_SIZE, 815, -2072.86f, -2320.87f, 45);
    g_at[0] = -2075; g_at[1] = -2316; g_at[2] = 31;
    frames(2 * SCAN_FRAMES);
    check(g_plant_count == 2 && g_room_count == 1 && building_flags(0) == 0, "a wild bush in a room is hidden, and nobody walks into it");
    check(building_flags(1) == 0x81 && building_flags(2) == 0x81 && building_flags(3) == 0x81, "a bush outside, a plant in a pot, and one far above stay");
}

static int g_seated;
static void *__cdecl fake_grass(float *place, void *a, void *b, void *c, uint32_t d, uint32_t e) {
    (void)b; (void)c; (void)d; (void)e;
    memcpy(place, a, 12);
    return place;
}
static int __cdecl fake_seat(int model, void *effect, Place place, void *entity, int decisions) {
    (void)effect; (void)entity;
    g_seated += model == 93 && place.z == 31 && decisions == 7;
    return 1;
}

static void test_grass_and_seats(void) {
    settings("[Room1]\nSpace=-2075.2, -2316.7, 53.0, 8.1, 9.2, 29.0, 34.0\n");
    g_at[0] = -2075; g_at[1] = -2316; g_at[2] = 31;
    frames(2 * SCAN_FRAMES);
    g_place_grass = fake_grass;
    g_add_seated = fake_seat;
    float inside[3] = {-2075, -2316, 29.2f}, outside[3] = {-2060, -2320, 29.2f}, under[3] = {-2075, -2316, 28.9f}, roof[3] = {-2075, -2316, 34.2f}, out[3];
    check(grass_hook(out, inside, 0, 0, 0, 0) == out && out[2] < -5000, "a tuft of grass in a room is out of the view");
    check(grass_hook(out, outside, 0, 0, 0, 0) == out && !memcmp(out, outside, 12), "a tuft beside the house stays");
    check(grass_hook(out, under, 0, 0, 0, 0) == out && out[2] < -5000, "a tuft on the ground just under the room is out of the view too");
    check(grass_hook(out, roof, 0, 0, 0, 0) == out && !memcmp(out, roof, 12), "grass on the roof stays");
    check(!seat_hook(93, 0, (Place){-2075, -2316, 31}, 0, 7) && !g_seated, "the game seats nobody in a room");
    check(seat_hook(93, 0, (Place){-2060, -2320, 31}, 0, 7) == 1 && g_seated == 1, "it still seats people outside");
}

/* A room of 10 x 8 m around (100, 200), with a window to the north and the smallest, a middle, a shell and a glass model. */
#define ROOM "[Room1]\nSpace=100, 200, 0, 5, 4, 10, 14\nOpening=100, 204, 0, 1, 1.5\nThing=1000, 101, 200, 11, 1\nThing=1001, 99, 201, 11, 2\nThing=1002, 100, 200, 10, 3\nThing=1003, 100, 204, 11, 0\n"

static void put_room(void) {
    memset(g_buildings.flags, 0x80, (size_t)g_buildings.size);
    put(&g_buildings, 0, BUILDING_SIZE, 1000, 101, 200, 11);
    put(&g_buildings, 1, BUILDING_SIZE, 1001, 99, 201, 11);
    put(&g_buildings, 2, BUILDING_SIZE, 1002, 100, 200, 10);
    put(&g_buildings, 3, BUILDING_SIZE, 1003, 100, 204, 11);
}

static void test_view(void) {
    settings(ROOM);
    put_room();
    check(g_room_count == 1 && g_opening_count == 1 && g_thing_count == 4 && g_rooms[1].things == 4, "reads a room with its openings and things");
    g_at[0] = 100; g_at[1] = 200; g_at[2] = 12;
    frames(2 * SCAN_FRAMES);
    check(drawn_from(100, 200, 12, "1111"), "from inside, everything is drawn");
    check(drawn_from(100, 215, 12, "1111"), "everything is drawn behind a window");
    check(drawn_from(100, 247, 12, "1111") && drawn_from(100, 256, 12, "0111"), "small things disappear when the window is 50 m away");
    check(drawn_from(100, 251, 12, "0111") && drawn_from(100, 249, 12, "1111"), "and come back at 45 m");
    check(drawn_from(100, 300, 12, "0011"), "only the walls and the glass are left when it is 95 m away");
    check(drawn_from(100, 180, 12, "0001"), "from behind the building, only the glass is drawn");
    check(drawn_from(120, 201, 12, "1111"), "the room is there before the camera comes around the corner");
    check(drawn_from(120, 199, 12, "0001"), "further back it is not");
    check(drawn_from(100, 195, 12, "1111"), "with the camera close to the wall, the room is drawn");
    g_angle = 20;
    check(drawn_from(100, 300, 12, "1111"), "with a zoom, everything is drawn from 95 m");
    g_angle = 70;
    drawn_from(100, 180, 12, "0001");
    g_buildings.flags[0] = 0x80;
    put(&g_buildings, 4, BUILDING_SIZE, 1000, 101, 200, 11);
    drawn_from(100, 215, 12, "1111");
    frames(2 * SCAN_FRAMES);
    drawn_from(100, 180, 12, "0001");
    check(!is_drawn(&g_buildings, 4, BUILDING_SIZE), "a building that the game made again is found again");
    settings("[Room1]\nSpace=100, 200, 0, 5, 4, 10, 14\nThing=1001, 99, 201, 11, 2\nThing=1002, 100, 200, 10, 3\n");
    put_room();
    g_at[0] = 100; g_at[1] = 180;
    frames(2 * SCAN_FRAMES);
    check(drawn_from(100, 180, 12, "1111"), "a room without openings is drawn from behind");
}

/* The room of ROOM has a cellar below it, with a stair in the north-east corner. Upstairs, people see it only from the corner. */
static void test_part(void) {
    settings("[Room1]\nSpace=100, 200, 0, 5, 4, 5, 14\nThing=1000, 101, 200, 11, 1\n"
             "[Room2]\nSpace=100, 200, 0, 5, 4, 5, 9.8\nView=103, 202, 0, 2, 2, 9.8, 14\nThing=1001, 99, 201, 6, 2\nThing=1002, 100, 200, 5, 3\nThing=1003, 100, 203, 6, 0\n");
    memset(g_buildings.flags, 0x80, (size_t)g_buildings.size);
    put(&g_buildings, 0, BUILDING_SIZE, 1000, 101, 200, 11);
    put(&g_buildings, 1, BUILDING_SIZE, 1001, 99, 201, 6);
    put(&g_buildings, 2, BUILDING_SIZE, 1002, 100, 200, 5);
    put(&g_buildings, 3, BUILDING_SIZE, 1003, 100, 203, 6);
    g_at[0] = 100; g_at[1] = 200; g_at[2] = 12;
    frames(2 * SCAN_FRAMES);
    check(g_room_count == 2 && g_view_count == 1 && g_rooms[2].views == 1 && g_rooms[1].views == 0, "reads a part with the box from which people see it");
    check(drawn_from(97, 198, 12, "1001"), "upstairs, away from the stair, the cellar is not drawn");
    check(drawn_from(102, 202, 12, "1111"), "at the stair, it is");
    check(drawn_from(102, 202, 9.9f, "1111") && drawn_from(102, 202, 9.7f, "1111") && drawn_from(100, 200, 7, "1111"), "and all the way down, and in the cellar");
    check(drawn_from(100, 230, 12, "1001") && drawn_from(100, 206, 7, "1001"), "from the street it is not");
    settings("[Room1]\nSpace=100, 200, 0, 5, 4, 5, 9.8\nOpening=100, 204, 0, 1, 1.5\nView=103, 202, 0, 2, 2, 9.8, 14\nThing=1002, 100, 200, 5, 3\n");
    for (int i = 0; i < 4; i++) *flags_of(entity(&g_buildings, i, BUILDING_SIZE)) |= IS_VISIBLE;
    frames(2 * SCAN_FRAMES);
    check(drawn_from(100, 220, 7, "1111") && drawn_from(100, 180, 7, "1101"), "a part can have a window too");
}

static void test_others_hide(void) {
    settings(ROOM);
    put_room();
    *flags_of(entity(&g_buildings, 1, BUILDING_SIZE)) &= ~IS_VISIBLE;
    drawn_from(100, 180, 12, "");
    frames(2 * SCAN_FRAMES);
    check(drawn_from(100, 215, 12, "1011"), "what someone else has hidden stays hidden");
}

static void test_mission_camera(void) {
    settings(ROOM "Thing=1533, 100, 204, 10, 0\n[Cameras]\nCamera1=100, 203, 12, 1\n");
    put_room();
    /* The door is an object now, so the game has hidden its dummy. Another door is still a dummy. */
    put(&g_dummies, 0, DUMMY_SIZE, 1533, 100, 204, 10);
    *flags_of(entity(&g_dummies, 0, DUMMY_SIZE)) &= ~IS_VISIBLE;
    put(&g_objects, 0, OBJECT_SIZE, 1533, 100, 204, 10);
    put(&g_objects, 1, OBJECT_SIZE, 1533, 150, 204, 10);
    g_at[0] = 100; g_at[1] = 210; g_at[2] = 12;
    frames(2 * SCAN_FRAMES);
    check(drawn_from(100, 203, 12, "0000") && !is_drawn(&g_objects, 0, OBJECT_SIZE) && is_drawn(&g_objects, 1, OBJECT_SIZE), "a mission camera inside hides the room, and nothing else");
    check(drawn_from(100, 210, 12, "1111") && is_drawn(&g_objects, 0, OBJECT_SIZE), "afterwards the room is back");
    check(!is_drawn(&g_dummies, 0, DUMMY_SIZE), "the dummy of a door that is an object stays hidden");
}

static uint8_t *ped(int slot) { return entity(&g_peds, slot, PED_SIZE); }
static int sees(int slot) { return is_drawn(&g_peds, slot, PED_SIZE); }
static int door_flags(int slot) { return *(int *)(entity(&g_objects, slot, OBJECT_SIZE) + 0x40); }

static Script *g_intman;
static int g_clerks; /* 1 in our room, 2 in the original room, 3 in both */

/* What the scripts of the game do in one frame. INTMAN (main.scm, 0x25D51 to 0x268DB) starts the shop of an area and ends it when the area
 * changes. OTBSHP (script.img) makes the staff, and removes it when the area is 0 or STOP_SHOP is 1. area: what Open San Andreas reports. */
static void run_scripts(int area, int in_our_room) {
    int32_t *remembered = (int32_t *)(g_script + SHOP_AREA), *stop = (int32_t *)(g_script + STOP_SHOP);
    if (!area || *stop == 1) g_clerks = 0;
    if (!g_intman || g_intman->wake_time > GAME_TIME) return;
    if (!g_intman->locals[0]) {
        if (!area) return;
        *remembered = area;
        *stop = 0;
        g_clerks |= in_our_room ? 1 : 2;
        g_intman->locals[0] = 1;
    } else if (area != *remembered) {
        *stop = 0;
        g_intman->locals[0] = 0;
    }
}

static void stand(float x, float y, float z) {
    float at[3] = {x, y, z};
    memcpy(g_player + 4, at, sizeof at);
    g_at[0] = x; g_at[1] = y; g_at[2] = z;
    draw_rooms();
    close_rooms();
}

/* The shop of ROOM has its street door in the north wall. CAT4 plays in the original room, which is 1000 m above the street. */
static void test_missions(void) {
    static Door d[3];
    static uint8_t free_slots[3];
    static Script intman = {.name = "intman"}, cat4 = {.name = "cat4", .is_mission = 1}, other = {.name = "CAT4"};
    static uint8_t people[8][PED_SIZE], people_flags[8];
    const float back = 11.0f; /* 10 in the map file, and 1 m higher in the game */
    memset(people_flags, 0x80, sizeof people_flags);
    g_peds = (List){people, people_flags, 8};
    memset(g_objects.flags, 0x80, (size_t)g_objects.size);
    g_entrances = (List){d, free_slots, 3};
    for (int i = 0; i < 3; i++) {
        float x = i == 1 ? 900 : 100, y = 204, z = i == 2 ? 1003 : -89;
        d[i] = (Door){.left = x - 1, .right = x + 1, .bottom = y - 1, .top = y + 1, .z = z};
        memcpy(d[i].name, i == 2 ? "GENWRHS" : "GENOTB", 7);
    }
    settings("[Missions]\nMission1=GENOTB, 100, 204, 10, CAT4, 1\nDoor1=12310, 99.5, 204, 10, 1\nDoor2=5, 1, 1, 1, 9\nMission2=GENOTB, 1\n" ROOM);
    check(g_mission_count == 1 && g_mission_door_count == 1 && g_missions[1].room == 1, "reads the missions and skips bad lines");
    put(&g_objects, 0, OBJECT_SIZE, 12310, 99.5f, 204, 10);
    put(&g_objects, 1, OBJECT_SIZE, 12310, 300, 204, 10);
    put(&g_peds, 0, PED_SIZE, 0, 0, 0, 0);
    put(&g_peds, 1, PED_SIZE, 172, 102, 201, 11);  /* staff */
    put(&g_peds, 2, PED_SIZE, 298, 100, 206, 11);  /* Catalina at the door */
    put(&g_peds, 3, PED_SIZE, 11, 101, 199, 11);   /* someone whom another script hides */
    *flags_of(ped(3)) &= ~IS_VISIBLE;
    g_player = ped(0);

    g_scripts = &intman;
    stand(100, 200, 11);
    other.next = &intman;
    g_scripts = &other;
    stand(100, 206, 11);
    check(d[0].z == -89 && !door_flags(0) && sees(1) && !intman.wake_time, "without the mission, or with another script of that name, the shop is open");

    cat4.next = &intman;
    g_scripts = &cat4;
    stand(-500, 0, 30);
    check(d[0].z == back && d[1].z == -89 && d[2].z == 1003, "when the mission starts far away, only the teleport of this building is back");
    check(door_flags(0) == DOOR_LOCKED && !door_flags(1) && sees(1) && !intman.wake_time, "and the door of our room is locked");
    stand(100, 204.3f, 11);
    check(door_flags(0) == DOOR_LOCKED && d[0].z == back && !sees(1) && sees(2) && sees(0) && !sees(3), "on the doorstep it stays locked, and only the people in the shop are hidden");
    check(intman.wake_time == GAME_TIME + STILL, "and the shop does not start in our room");
    intman.wake_time = 0;
    *(uint32_t *)(entity(&g_objects, 0, OBJECT_SIZE) + 0x40) = 0;
    *flags_of(ped(1)) |= IS_VISIBLE;
    stand(100, 204.3f, 11);
    check(door_flags(0) == DOOR_LOCKED && !sees(1) && g_people.count == 1, "a door that opens again, and a clerk who appears again, are locked and hidden again");
    intman.wake_time = 0;
    g_area = 3;
    stand(830, 7, 1004);
    check(!intman.wake_time && d[0].z == back && door_flags(0) == DOOR_LOCKED, "in the original room, its shop starts as always");

    g_scripts = &intman; /* the mission failed in there */
    stand(830, 7, 1004);
    check(d[0].z == back && door_flags(0) == DOOR_LOCKED && !sees(1), "when the mission ends in the original room, ours stays closed while CJ is in there");
    g_area = 0;
    stand(100, 208, 11);
    check(d[0].z < -80 && d[2].z == 1003 && !door_flags(0) && sees(1) && !sees(3), "after the mission, however it ended, our room is as before");
    int locks = g_locks;
    stand(100, 206, 11);
    check(!door_flags(0) && g_locks == locks, "and it stays open");

    stand(100, 200, 11);
    g_scripts = &cat4;
    stand(100, 200, 11);
    check(!door_flags(0) && d[0].z < -80 && sees(1), "when the mission starts while CJ is in our room, he can go out");
    stand(100, 204.8f, 11);
    check(!door_flags(0) && d[0].z < -80, "also while he is in the door");
    stand(100, 206, 11);
    check(door_flags(0) == DOOR_LOCKED && d[0].z == back && !sees(1), "and the room is closed behind him");
    stand(100, 200, 11);
    check(!door_flags(0) && d[0].z < -80, "if something puts him in the closed room, the door opens");
    stand(100, 206, 11);

    /* CJ comes out of our shop while its staff is there. He walks to the teleport without leaving the box of Open San Andreas. */
    g_intman = &intman;
    g_scripts = &intman;
    stand(100, 200, 11);
    memset(intman.locals, 0, sizeof intman.locals);
    intman.wake_time = 0;
    run_scripts(3, 1);
    check(g_clerks == 1 && intman.locals[0] == 1, "our shop has its staff");
    g_scripts = &cat4;
    stand(100, 200, 11);
    run_scripts(3, 1);
    check(g_clerks == 1, "it keeps them while CJ is inside, also when the mission has started");
    for (int i = 0; i < 10; i++) {
        stand(100, 205.5f, 11);
        run_scripts(3, 1);
    }
    check(!g_clerks && !intman.locals[0], "at the door, the staff goes, and INTMAN is ready for a new shop");
    intman.wake_time = 0;
    g_area = 3;
    stand(830, 7, 1004);
    run_scripts(3, 0);
    check(g_clerks == 2, "and the original room gets its own staff");
    stand(830, 7, 1004);
    run_scripts(3, 0);
    check(g_clerks == 2 && intman.locals[0] == 1, "which stays");

    /* The same, but he goes through the teleport in the second frame. */
    g_area = 0;
    g_scripts = &intman;
    stand(100, 230, 11);
    run_scripts(0, 0);
    stand(100, 200, 11);
    run_scripts(3, 1);
    g_scripts = &cat4;
    stand(100, 200, 11);
    stand(100, 205.5f, 11);
    run_scripts(3, 1);
    g_area = 3;
    for (int i = 0; i < 10; i++) {
        stand(830, 7, 1004);
        run_scripts(3, 0);
    }
    check(g_clerks == 2 && intman.locals[0] == 1, "also when he is through the teleport before the staff has gone");
    g_area = 0;
    g_intman = NULL;
    stand(100, 206, 11);

    d[0].z = -89; /* a save was loaded in the middle of the mission */
    g_scripts = &intman;
    stand(-500, 0, 30);
    check(d[0].z < -80 && !door_flags(0) && sees(1), "after loading a save, the room is open");
    d[0].z = -89;
    settings("");
    g_scripts = NULL;
}

static void test_limits(void) {
    static char text[(MOST_ROOMS + 2) * 80];
    char message[64];
    snprintf(message, sizeof message, "more than %d rooms", MOST_ROOMS);
    int at = 0;
    for (int i = 1; i <= MOST_ROOMS + 2; i++) at += snprintf(text + at, sizeof text - at, "[Room%d]\nSpace=%d, 0, 0, 5, 4, 10, 14\nThing=1000, %d, 0, 11, 1\n", i, i * 20, i * 20);
    remove(g_log);
    settings(text);
    char line[256];
    int told = 0;
    FILE *f = fopen(g_log, "r");
    while (f && fgets(line, sizeof line, f)) told += strstr(line, message) != NULL;
    if (f) fclose(f);
    check(g_room_count == MOST_ROOMS && g_thing_count == MOST_ROOMS && told == 1, "too many rooms give one message, and the others work");
    settings("[Room1]\nThing=1000, 1, 2, 3, 1\n[Room1]\nSpace=1,2,3\n[Nothing]\nX=1\n");
    check(!g_room_count && !g_thing_count, "bad lines are skipped");
}

static Glow g_glow;
static int g_osa_glows;
static const uint8_t *g_osa_entity;

static void __cdecl fake_register_glow(Glow glow) {
    g_glow = glow;
}

/* Open San Andreas changes the same call. It reads the entity from ebp and then goes on to the function that it found in the call. */
__attribute__((used)) static void *volatile g_osa_next;
__attribute__((used)) static void __cdecl osa_glow(const uint8_t *entity) {
    g_osa_entity = entity;
    g_osa_glows++;
}
__attribute__((naked)) static void osa_hook(void) {
    __asm__("pushal\n pushl %ebp\n call _osa_glow\n addl $4, %esp\n popal\n jmp *_g_osa_next\n");
}

/* The call of the game, in memory where replace_call can change it: call <target>, ret. */
static uint8_t *g_call;
static void make_call(void) {
    if (!g_call) g_call = VirtualAlloc(NULL, 16, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
    g_call[0] = 0xE8;
    *(int32_t *)(g_call + 1) = (int32_t)((uint8_t *)fake_register_glow - (g_call + 5));
}

/* Do what the game does: the entity in ebp, the arguments on the stack, then the call. Return whether ebx, esi, edi and ebp are the same
 * afterwards. */
__attribute__((naked)) static int __cdecl call_with(const uint8_t *entity __attribute__((unused)), const Glow *glow __attribute__((unused)), void *code __attribute__((unused))) {
    __asm__("pushl %ebp\n pushl %ebx\n pushl %esi\n pushl %edi\n"
            "movl 20(%esp), %ebp\n movl 24(%esp), %esi\n movl 28(%esp), %eax\n"
            "subl $84, %esp\n movl %esp, %edi\n movl $21, %ecx\n cld\n rep movsl\n"
            "movl $0x1234, %ebx\n movl $0x5678, %esi\n movl $0x9ABC, %edi\n"
            "movl 1(%eax), %ecx\n leal 5(%eax,%ecx), %eax\n call *%eax\n"
            "addl $84, %esp\n"
            "xorl $0x1234, %ebx\n xorl $0x5678, %esi\n xorl $0x9ABC, %edi\n xorl 20(%esp), %ebp\n"
            "orl %esi, %ebx\n orl %edi, %ebx\n orl %ebp, %ebx\n xorl %eax, %eax\n testl %ebx, %ebx\n sete %al\n"
            "popl %edi\n popl %esi\n popl %ebx\n popl %ebp\n ret\n");
}

static int light(const uint8_t *entity) {
    struct { Glow glow; uint32_t rest[4]; } a = {.glow = {.id = 7, .red = 185, .size = .24f, .far_away = 3000, .reflection = 1, .check_obstacles = 1, .pull = .8f}};
    return call_with(entity, &a.glow, g_call);
}

static int is_changed(void) {
    return !g_glow.check_obstacles && !g_glow.reflection && g_glow.pull == GLOW_PULL && g_glow.far_away == SMALL_METRES && g_glow.id == 7 && g_glow.red == 185 && g_glow.size == .24f;
}
static int is_as_before(void) { return g_glow.check_obstacles == 1 && g_glow.reflection == 1 && g_glow.pull == .8f && g_glow.far_away == 3000 && g_glow.size == .24f; }

static void test_lamps(void) {
    settings(ROOM);
    put_room();
    put(&g_buildings, 4, BUILDING_SIZE, 1000, 101, 204.5f, 11); /* a lamp of the same model at the porch */
    put(&g_buildings, 5, BUILDING_SIZE, 1226, 101, 200, 11);    /* a street lamp */
    const uint8_t *lamp = entity(&g_buildings, 0, BUILDING_SIZE), *porch = entity(&g_buildings, 4, BUILDING_SIZE), *street = entity(&g_buildings, 5, BUILDING_SIZE);
    make_call();
    check(light(lamp) && is_as_before(), "without the add-on, a glow has the values of the game");
    g_register_glow = replace_call(g_call, (void *)glow_hook);
    check(light(lamp) && is_changed(), "the glow of a lamp in a room is compared with the depth of the picture, close to the lamp, up to 45 m");
    check(light(porch) && is_as_before() && light(street) && is_as_before(), "the lamp at the porch and the street lamp stay as they are");
    g_osa_next = replace_call(g_call, (void *)osa_hook);
    check(light(lamp) && is_changed() && g_osa_entity == lamp && g_osa_glows == 1, "it works when Open San Andreas changes the call after us");
    make_call();
    g_osa_next = replace_call(g_call, (void *)osa_hook);
    g_register_glow = replace_call(g_call, (void *)glow_hook);
    check(light(lamp) && is_changed() && g_osa_entity == lamp && g_osa_glows == 2, "and when it does so before us");
    check(light(street) && is_as_before() && g_osa_entity == street, "a street lamp still goes through both");
    Glow near_glow = {.far_away = 2, .pull = .1f};
    change_glow(lamp, &near_glow);
    check(near_glow.far_away == 2 && near_glow.pull == .1f, "smaller distances stay");
    make_call();
    make_call();
    g_call[0] = 0x90;
    check(!replace_call(g_call, (void *)glow_hook), "code that is not a call stays as it is");
}

/* A hundred rooms with 60 things each, of which 30 are chairs of one model, and 6 lamps that are one model in every room. */
static void test_cost(int parts) {
    static char text[1000000];
    int at = 0;
    for (int i = 1; i <= 100; i++) {
        at += snprintf(text + at, sizeof text - at, "[Room%d]\nSpace=%d, 0, 0, 5, 4, 10, 14\n", i, i * 20);
        if (parts) at += snprintf(text + at, sizeof text - at, "View=%d, 0, 0, 5, 4, 10, 14\n", i * 20);
        for (int k = 0; k < 60; k++) at += snprintf(text + at, sizeof text - at, "Thing=%d, %d.%02d, 0, 11, 1\n", k < 6 ? 1000 : k < 36 ? 1001 : 1002 + k, i * 20, k);
    }
    settings(text);
    put(&g_buildings, 0, BUILDING_SIZE, 1000, 20, 0, 11); /* in the first room, which is the last one in the list */
    make_call();
    g_register_glow = replace_call(g_call, (void *)glow_hook);
    LARGE_INTEGER a, b, f;
    enum { TIMES = 100000 };
    QueryPerformanceFrequency(&f);
    QueryPerformanceCounter(&a);
    for (int i = 0; i < TIMES; i++) light(entity(&g_buildings, 0, BUILDING_SIZE));
    QueryPerformanceCounter(&b);
    double each = (double)(b.QuadPart - a.QuadPart) * 1e6 / (double)f.QuadPart / TIMES;
    printf("      %.3f microseconds for one glow, %.1f for the 30 lamps of five rooms in one frame\n", each, each * 30);
    g_at[0] = 5000; /* no place is near */
    frames(1);
    QueryPerformanceCounter(&a);
    for (int i = 0; i < TIMES; i++) draw_rooms();
    QueryPerformanceCounter(&b);
    printf("      %.2f microseconds in a frame for 100 %s that are all far away\n", (double)(b.QuadPart - a.QuadPart) * 1e6 / (double)f.QuadPart / TIMES, parts ? "parts" : "places");
    check(g_thing_count == 6000 && is_changed() && each * 30 < 20, "the lamps in view cost less than 20 microseconds per frame");
}

static double microseconds(void) {
    LARGE_INTEGER now, each;
    QueryPerformanceCounter(&now);
    QueryPerformanceFrequency(&each);
    return (double)now.QuadPart * 1e6 / (double)each.QuadPart;
}

/* 1,000 rooms with the same furniture, and all of it on the map, with 20,000 other buildings and 1,000 wild plants. */
static void test_many_places(void) {
    enum { ROOMS = 1000, THINGS = 17, OTHERS = 20000, PLANTS = 1000, ROUNDS = 20 };
    static char text[ROOMS * (THINGS + 4) * 60];
    static uint8_t things[(ROOMS * THINGS + OTHERS + PLANTS) * BUILDING_SIZE], flags[ROOMS * THINGS + OTHERS + PLANTS];
    const List before = g_buildings;
    int at = snprintf(text, sizeof text, "[Plants]\nModels=815\n"), slot = 0, found = 0;
    g_buildings = (List){things, flags, ROOMS * THINGS + OTHERS + PLANTS};
    for (int i = 0; i < ROOMS; i++) {
        float x = (float)(i % 40) * 145 - 2900, y = (float)(i / 40) * 230 - 2900;
        at += snprintf(text + at, sizeof text - at, "[Room%d]\nSpace=%.1f, %.1f, 0, 6, 5, 10, 14\nOpening=%.1f, %.1f, 0, 1, 1.5\n", i + 1, x, y, x, y + 5);
        for (int k = 0; k < THINGS; k++) {
            float tx = x - 4 + (float)k * 0.5f;
            at += snprintf(text + at, sizeof text - at, "Thing=%d, %.2f, %.2f, 11, %d\n", 1000 + k, tx, y, k % 3 + 1);
            put(&g_buildings, slot++, BUILDING_SIZE, 1000 + k, tx, y, 11);
        }
    }
    for (int i = 0; i < OTHERS; i++) put(&g_buildings, slot++, BUILDING_SIZE, 5000 + i % 3000, (float)(i % 200) * 29 - 2900, (float)(i / 200) * 58 - 2900, 10);
    for (int i = 0; i < PLANTS; i++) put(&g_buildings, slot++, BUILDING_SIZE, 815, (float)(i % 30) * 5, 100 + (float)(i / 30) * 5, 10);
    settings(text);
    g_at[0] = 50; g_at[1] = 100; g_at[2] = 12;
    frames(3 * SCAN_FRAMES);
    for (int i = 0; i < g_thing_count; i++) found += g_things[i].slot == i;
    check(g_room_count == ROOMS && found == ROOMS * THINGS, "with 1,000 places, every thing is found");

    double start = microseconds();
    frames(ROUNDS * SCAN_FRAMES);
    double each = (microseconds() - start) / (ROUNDS * SCAN_FRAMES);
    printf("      %.1f microseconds in a frame\n", each);
    check(each < 100, "and a frame costs less than 100 microseconds");

    /* The camera jumps from one room to another one far away. */
    g_at[0] = g_rooms[1].box.x; g_at[1] = g_rooms[1].box.y;
    frames(2 * SCAN_FRAMES);
    int drawn = is_drawn(&g_buildings, 0, BUILDING_SIZE) && is_drawn(&g_buildings, 1, BUILDING_SIZE) && is_drawn(&g_buildings, 2, BUILDING_SIZE);
    g_at[0] = g_rooms[ROOMS].box.x; g_at[1] = g_rooms[ROOMS].box.y;
    frames(1);
    check(drawn && is_drawn(&g_buildings, (ROOMS - 1) * THINGS, BUILDING_SIZE), "after a jump of the camera, the room there is drawn in the first frame");
    frames(2 * SCAN_FRAMES);
    check(!is_drawn(&g_buildings, 0, BUILDING_SIZE) && !is_drawn(&g_buildings, 1, BUILDING_SIZE), "and the furniture of the room that it left is hidden soon");
    settings("");
    g_buildings = before;
}

/* The game can unload a map file and load it again. Then the same building is back in the same slot, and visible. */
static void test_loaded_again(void) {
    settings(ROOM);
    for (int i = 0; i < 4; i++) put(&g_buildings, i, BUILDING_SIZE, 1000 + i, g_things[i].x, g_things[i].y, g_things[i].z);
    frames(2 * SCAN_FRAMES);
    int hidden = drawn_from(100, -100, 11, "0001");
    for (int i = 0; i < 4; i++) put(&g_buildings, i, BUILDING_SIZE, 1000 + i, g_things[i].x, g_things[i].y, g_things[i].z);
    frames(2 * SCAN_FRAMES + FAR_FRAMES);
    check(hidden && drawn_from(100, -100, 11, "0001"), "things that the game has loaded again are hidden again");
    check(drawn_from(100, 206, 11, "1111"), "and drawn when the camera is near");
    settings("");
}

/* Things on both sides of a border between two cells of the list, and an object that stands a little beside its place. */
static void test_borders(void) {
    int same = 1;
    settings("[Room1]\nSpace=0, 0, 0, 90, 90, -20, 20\nThing=1000, 64, -64, 0, 1\nThing=1000, 63.99, -64.01, 5, 1\nThing=1000, -0.01, 0.01, 0, 1\n");
    for (int i = 0; i < 3; i++)
        for (int k = 0; k < 9; k++) {
            const float x = (float)(k % 3 - 1), y = (float)(k / 3 - 1);
            const Thing *t = &g_things[i];
            put(&g_objects, 0, OBJECT_SIZE, 1000, t->x + 0.29f * x, t->y + 0.29f * y, t->z);
            same &= is_our_thing(entity(&g_objects, 0, OBJECT_SIZE));
            put(&g_buildings, 0, BUILDING_SIZE, 1000, t->x + 0.019f * x, t->y + 0.019f * y, t->z);
            g_buildings.flags[0] = 1;
            g_things[i].slot = -1;
            look_at_building(0, entity(&g_buildings, 0, BUILDING_SIZE));
            same &= g_things[i].slot == 0;
        }
    check(same, "things at the border of two cells are found from every side");
    put(&g_objects, 0, OBJECT_SIZE, 1000, 64.4f, -64, 0);
    check(!is_our_thing(entity(&g_objects, 0, OBJECT_SIZE)), "and one that is 0.4 m away is not ours");
    g_objects.flags[0] = g_buildings.flags[0] = 0x80;
    settings("");
}

static int bit_with_cj_at(float x, float y, float z, int area) {
    stand(x, y, z);
    g_area = area;
    keep_save_icons();
    g_area = 0;
    return g_script[SAVE_TEST + 6];
}

static void test_saves(void) {
    static const uint8_t test[] = {0xB4, 0x88, 0x02, 0x18, 0x06, 0x04, WAITING_BIT};
    settings("[Saves]\nSave1=215.894, -112.278, 4.803\nSave2=nonsense\n");
    check(g_save_count == 1, "reads the save icons and skips a bad line");
    memset(g_script + SAVE_TEST, 0x55, sizeof test);
    check(bit_with_cj_at(210, -112, 4.9f, 0) == 0x55, "another script stays as it is");
    memcpy(g_script + SAVE_TEST, test, sizeof test);
    check(bit_with_cj_at(210, -112, 4.9f, 0) == OTHER_BIT, "in our house the save script does not look for her");
    check(bit_with_cj_at(257.7f, -154.8f, 4, 0) == WAITING_BIT, "beside her it does");
    check(bit_with_cj_at(210, -112, 4.9f, 0) == OTHER_BIT && bit_with_cj_at(210, -112, 4.9f, 8) == WAITING_BIT, "and in other interiors");
    check(!memcmp(g_script + SAVE_TEST, test, sizeof test), "the rest of the script is the same");
}

int main(int argc, char **argv) {
    if (argc < 2) return 2;
    static uint8_t b[8][BUILDING_SIZE], d[8][DUMMY_SIZE], o[8][OBJECT_SIZE], flags[3][8];
    memset(flags, 0x80, sizeof flags);
    g_buildings = (List){b, flags[0], 8};
    g_dummies = (List){d, flags[1], 8};
    g_objects = (List){o, flags[2], 8};
    g_list = list;
    g_save = fake_save;
    g_settings = argv[1];
    snprintf(g_log, sizeof g_log, "%s.log", argv[1]);
    test_icons();
    test_dates();
    test_plants();
    test_grass_and_seats();
    test_view();
    test_part();
    test_others_hide();
    test_mission_camera();
    test_lamps();
    test_cost(0);
    test_cost(1);
    test_missions();
    test_saves();
    test_limits();
    test_borders();
    test_loaded_again();
    test_many_places();
    g_no_game = 1;
    frames(3);
    printf("%d failed\n", failed);
    return failed;
}
