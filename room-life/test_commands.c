/* Runs commands of the add-on with the real code of the game, to see that the game reads our arguments and that we read its results.
 *     test_commands.exe <gta_sa.exe>
 * build.sh puts the test at 0x200000, so its large array covers the addresses of the game, and we load the game where it belongs. */
#include "game.c"
#include <stdio.h>

static uint8_t g_space[0x1400000]; /* the code and the data of the game go here */
static int g_failed;
static void check(int ok, const char *what) {
    printf("%s  %s\n", ok ? "ok    " : "FAILED", what);
    g_failed += !ok;
}

static int load(const char *path) {
    static uint8_t header[0x1000];
    uint8_t *first = g_space, *last = first + sizeof g_space;
    DWORD old;
    FILE *f = fopen(path, "rb");
    if (!f || (uintptr_t)first > 0x401000 || !VirtualProtect(g_space, sizeof g_space, PAGE_EXECUTE_READWRITE, &old)) return 0;
    fread(header, 1, sizeof header, f);
    const IMAGE_NT_HEADERS32 *nt = (void *)(header + ((IMAGE_DOS_HEADER *)header)->e_lfanew);
    const IMAGE_SECTION_HEADER *s = IMAGE_FIRST_SECTION(nt);
    for (int i = 0; i < nt->FileHeader.NumberOfSections; i++) {
        uint8_t *from = (uint8_t *)0x400000 + s[i].VirtualAddress, *to = from + s[i].SizeOfRawData, *start = from;
        if (to > last) to = last;
        if (start >= to) continue;
        fseek(f, (long)(s[i].PointerToRawData + (uint32_t)(start - from)), SEEK_SET);
        fread(start, 1, (size_t)(to - start), f);
    }
    fclose(f);
    return 1;
}

static uint8_t g_person[2][PERSON_SIZE], g_flags[2] = {0x80, 0x05};
static Pool g_pool = {(uint8_t *)g_person, g_flags, 2};

/* Asks for a model from deeper in the stack than its caller. */
static __attribute__((noinline)) void ask_deeper(int model) {
    volatile uint8_t space[500];
    space[0] = 0;
    command(REQUEST_MODEL, "i", model);
    space[1] = space[0];
}

int main(int argc, char **argv) {
    setvbuf(stdout, NULL, _IONBF, 0);
    if (argc < 2 || !load(argv[1])) return 2;

    *(uint8_t *)0xB70153 = 21;
    *(uint8_t *)0xB70152 = 37;
    command(GET_TIME_OF_DAY, "");
    check(results[0] == 21 && results[1] == 37, "two results: the time of the day");
    check(game_minute() == 21 * 60 + 37, "we read the same clock");

    *(Pool **)0xB74490 = &g_pool;
    *(float *)(void *)(g_person[1] + 0x540) = 87;
    command(GET_CHAR_HEALTH, "i", 0x105);
    check(results[0] == 87, "the health of a person, by his handle");
    check(thing_of(people(), PERSON_SIZE, 0x105) == g_person[1] && !thing_of(people(), PERSON_SIZE, 0x104) && !thing_of(people(), PERSON_SIZE, 5), "we find the same person");
    check(!command(IS_CHAR_DEAD, "i", 0x105) && command(IS_CHAR_DEAD, "i", 0x104), "a condition: he is alive, and an old handle is not");
    /* The game's own code that takes a place for a new person or object, when the only free one was used 127 times. */
    static struct { Pool pool; int32_t first; uint8_t owns, more[3]; } list;
    static uint8_t place[PERSON_SIZE], flag;
    list.pool = (Pool){place, &flag, 1};
    list.first = -1;
    flag = 0xFF;
    *(void **)0xB74490 = &list;
    check(((void *(__cdecl *)(uint32_t))0x5E4720)(PERSON_SIZE) == place && flag == 0, "the first place gives the handle 0 after 127 people");
    *(float *)(void *)(place + 0x540) = 55;
    command(GET_CHAR_HEALTH, "i", 0);
    check(results[0] == 55, "and the commands of the game accept 0 for him");
    list.first = -1;
    flag = 0xFF;
    *(void **)0xB7449C = &list;
    check(((void *(__cdecl *)(uint32_t))0x5A1EE0)(OBJECT_SIZE) == place && flag == 0, "the same for objects");
    *(Pool **)0xB74490 = &g_pool;
    uint8_t **space = (uint8_t **)0x468D5E;
    check(*space == (uint8_t *)0xA49960, "the place of the global variables is where we read it");
    *(int32_t *)(void *)(*space + PLAYER_CHAR) = 0x105;
    check(!command(IS_CHAR_DEAD, "p"), "the character of the player, from its variable");

    /* Two scripts that run. */
    static Script scripts[2] = {{.name = "main"}, {.name = "arpdq1"}};
    scripts[0].next = &scripts[1];
    *(Script **)0xA8B42C = scripts;
    set_script_variable("ARPDQ1", MAY_RUN_VARIABLE, 1);
    check(scripts[1].locals[MAY_RUN_VARIABLE] == 1 && scripts[0].locals[MAY_RUN_VARIABLE] == 0, "the variable of one script, by its name");
    check(!mission_runs("ARPDQ1"), "a script that is no mission");
    scripts[1].is_mission = 1;
    check(mission_runs("ARPDQ1") && !mission_runs("QUARRY"), "a mission, by its name");
    *(Script **)0xA8B42C = NULL;

    /* The game keeps a list of 75 entries with every model that a script asked for, and gives a model back only when no other script is there. */
    typedef struct { int32_t what; void *script; uint16_t kind, unused; } Resource;
    const Resource *resources = (const Resource *)(void *)0xA485A8;
    int entries = 0;
    *(uint8_t *)(0x8E4CD0 + 200 * 20) = 2; /* the game loads this model already */
    command(REQUEST_MODEL, "i", 200);
    ask_deeper(200);
    for (int i = 0; i < 75; i++) entries += resources[i].kind && resources[i].what == 200;
    check(entries == 1, "for the game, all our commands come from the same script");

    /* The pad of the game, with D-pad right and left just pressed. */
    int16_t *pad = PAD;
    memset(pad, 0, 0x134);
    check(!pressed_yes() && !pressed_no(), "no button");
    pad[0x16 / 2] = 255;
    check(pressed_yes() && !pressed_no(), "D-pad right is yes in the game without GInput");
    pad[0x46 / 2] = 255;
    check(!pressed_yes(), "it counts once");
    pad[0x14 / 2] = 255;
    check(pressed_no(), "D-pad left is no in the game without GInput");
    pad[LEFT_SHOULDER] = 255;
    check(!pressed_no(), "nothing while the left shoulder is held");
    pad[LEFT_SHOULDER] = 0;
    pad[0x10E / 2] = 1;
    check(!pressed_no(), "nothing while CJ has no control");

    /* A model with a screen: its archive has the textures "first" and "second". */
    static uint8_t textures[2][0x60], archive_flags[2] = {0x80, 0};
    static struct { uint8_t head[8]; void *next, *last; } dictionary;
    static Archive archives[2];
    static Pool archive_list = {(uint8_t *)archives, archive_flags, 2};
    static Material material;
    static Material *materials[] = {&material};
    static Geometry geometry = {.materials = materials, .material_count = 1};
    static Atomic atomic = {.geometry = &geometry};
    static ModelInfo info = {.archive = 1, .atomic = &atomic};
    for (int i = 0; i < 2; i++) {
        strcpy((char *)textures[i] + TEXTURE_NAME, i ? "second" : "first");
        *(int *)(void *)(textures[i] + 0x54) = 2;                                     /* its uses */
        *(void **)(void *)(textures[i] + 8) = i ? (void *)&dictionary.next : textures[1] + 8; /* a ring of textures */
    }
    dictionary.next = textures[0] + 8;
    archives[1].dictionary = &dictionary;
    material.texture = textures[0];
    *(Pool **)0xC8800C = &archive_list;
    ((ModelInfo **)0xA9B0C8)[12000] = &info;
    check(set_screen(12000, "second", 200) && material.texture == textures[1] && material.colour[1] == 200, "a screen gets another texture");
    check(*(int *)(void *)(textures[0] + 0x54) == 1 && *(int *)(void *)(textures[1] + 0x54) == 3, "the game counts the uses of both textures");
    check(!set_screen(12000, "third", 200) && material.texture == textures[1], "a texture that does not exist changes nothing");
    check(!set_screen(12001, "first", 200), "a model that is not loaded");

    /* A building that is turned by 90 degrees, and its frame. */
    static uint8_t building[2][BUILDING_SIZE], building_flags[2] = {0x80, 1}, graphics[16], frame[0xB0];
    static struct { uint8_t rest[0xBC]; void *first, *last; } engine;
    static Pool building_list = {(uint8_t *)building, building_flags, 2};
    const Point here = {5, 6, 7};
    *(Pool **)0xB74498 = &building_list;
    *(void **)0xC97B24 = &engine;
    engine.first = engine.last = &engine.first;
    *(int16_t *)(void *)(building[1] + MODEL_AT) = 12000;
    *(Point *)(void *)(building[1] + 4) = here;
    *(float *)(void *)(building[1] + 0x10) = 1.5707963f;
    *(void **)(void *)(building[1] + 0x18) = graphics;
    *(void **)(void *)(graphics + 4) = frame;
    *(void **)(void *)(frame + 0xA0) = frame; /* it is its own root */
    check(find_building(12000, &here) == building[1] && !find_building(12000, &(Point){5, 6, 9}), "we find a building");
    turn_thing(building[1], 0, 90);
    const float *now = (const float *)(void *)(frame + 0x10);
    check(fabsf(now[1] - 1) < 1e-5f && fabsf(now[6] - 1) < 1e-5f && fabsf(now[8] - 1) < 1e-5f, "around its x axis: what was forward is now up");
    check(engine.first != &engine.first && frame[3] & 3, "the game will update the frame");
    printf("%d failed\n", g_failed);
    return g_failed != 0;
}
